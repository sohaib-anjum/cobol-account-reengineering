# Milestone 1: Architecture Recovery Report

**Course:** Software Reengineering, Fall 2026, KIET
**System:** Account Management System (COBOL), from `continuous-copilot/modernize-legacy-cobol-app`
**Baseline:** git tag `legacy-baseline`. No `.cob` file was changed in this milestone.

## 1. Summary

The system is a menu-driven console program of 99 lines in three COBOL files. It shows, credits and debits one account balance. It compiles without errors and appears to work, but reverse engineering found that:

1. **The data layer does nothing.** `DataProgram` never recognises the `READ` and `WRITE` requests it receives. The balance is really held in a second copy inside `Operations` (section 5).
2. **Money can disappear.** Crediting 999,000.00 to a balance of 1,000.00 leaves 0.00, with a success message.
3. **Input is changed silently.** Entering 100000.55 credits 100000.50, and entering -100 credits +100.
4. **Nothing is saved.** Every run starts again at 1,000.00.

## 2. Environment and compilation

| Item | Value |
|---|---|
| OS | Windows 10 Pro |
| Compiler | GnuCOBOL 3.2.0 (MinGW GCC 9.2.0), in `C:\GnuCOBOL32` |
| Build | `tools\build.cmd` |
| Underlying command | `cobc -x main.cob operations.cob data.cob -o build\accountsystem.exe` |

| Build | Result |
|---|---|
| Default | 0 errors, 0 warnings |
| `-Wall` | 0 errors, 0 warnings |
| `-Wall -Wextra` | 0 errors, 32 warnings, all "statement not terminated by END-..." |
| `-debug` (runtime checks) | Compiles, but aborts on the first view, credit or debit |

29 of the 32 warnings are only about style. The other three are unterminated `IF` statements (`operations.cob:16`, `operations.cob:20`, `data.cob:16`), which affect control flow (section 6). The `-debug` abort is the evidence that led to the main finding:

```text
libcob: data.cob:13: error: LINKAGE item PASSED-OPERATION (size 6) too small in the caller (size 4)
```

Evidence is in [listings/](listings/): cross-references (`*.lst`), `compiler-warnings.txt` and `sample-run.txt`.

## 3. Components and dependencies

```mermaid
flowchart TD
    U([User at console])
    subgraph main.cob
        M[MainProgram<br/>menu loop and dispatch]
    end
    subgraph operations.cob
        O[Operations<br/>prompts, rules, arithmetic, messages<br/>FINAL-BALANCE = 1000.00]
    end
    subgraph data.cob
        D[DataProgram<br/>intended balance store<br/>STORAGE-BALANCE = 1000.00]
    end
    U <-->|menu choice, messages| M
    U <-->|amount, results| O
    M -->|"CALL: 'TOTAL ', 'CREDIT', 'DEBIT '"| O
    O -.->|"CALL: 'READ', 'WRITE' + balance<br/>never recognised"| D
```

| Program | Intended role | Role recovered from the code |
|---|---|---|
| `MainProgram` | User interface | Menu, input and dispatch. Matches its intent. |
| `Operations` | Business logic | Business rules **plus** console I/O **plus** the real balance |
| `DataProgram` | Data storage | Called on every operation, but has no effect |

There are no files, database, copybooks or external libraries.

## 4. Call graph

```mermaid
flowchart LR
    ML["MainProgram.MAIN-LOGIC<br/>main.cob:10"] -->|"line 24: view"| OP["Operations<br/>operations.cob:13"]
    ML -->|"line 26: credit"| OP
    ML -->|"line 28: debit"| OP
    OP -->|"line 17: READ (view)"| DP["DataProgram<br/>data.cob:13"]
    OP -->|"line 23: READ (credit)"| DP
    OP -->|"line 25: WRITE (credit)"| DP
    OP -->|"line 31: READ (debit)"| DP
    OP -->|"line 34: WRITE (debit, if funds allow)"| DP
```

There are 8 static call sites: 3 from `MainProgram` and 5 from `Operations`. The graph has no cycles and no recursion.

## 5. Data schema and data flow

| Item | Location | Picture | Initial value | Purpose |
|---|---|---|---|---|
| `USER-CHOICE` | main.cob:6 | `9` | 0 | Menu choice, one digit |
| `CONTINUE-FLAG` | main.cob:7 | `X(3)` | `YES` | Loop control |
| `OPERATION-TYPE` | operations.cob:6 | `X(6)` | none | Copy of the parameter |
| `AMOUNT` | operations.cob:7 | `9(6)V99` | none | Amount typed by the user |
| `FINAL-BALANCE` | operations.cob:8 | `9(6)V99` | 1000.00 | Meant as a working copy, **actually the live balance** |
| `STORAGE-BALANCE` | data.cob:6 | `9(6)V99` | 1000.00 | Meant as the live balance, **never read or changed** |
| `OPERATION-TYPE` | data.cob:7 | `X(6)` | none | Copy of the parameter |
| `PASSED-OPERATION` | operations.cob:11, data.cob:10 | `X(6)` | linkage | Operation code |
| `BALANCE` | data.cob:11 | `9(6)V99` | linkage | Balance passed by reference |

`9(6)V99` means six digits, an implied decimal point and two decimals, with no sign. The range is 0.00 to 999,999.99.

### Intended and actual flow for a credit

```mermaid
sequenceDiagram
    actor User
    participant M as MainProgram
    participant O as Operations
    participant D as DataProgram
    User->>M: 2
    M->>O: 'CREDIT'
    O->>User: Enter credit amount
    User->>O: 500
    O->>D: 'READ' (4 bytes)
    Note over D: Receives READ + 2 NUL bytes<br/>Does not equal 'READ  '<br/>Intended: return balance. Actual: nothing
    O->>O: FINAL-BALANCE = 1000 + 500
    O->>D: 'WRITE' (5 bytes)
    Note over D: Receives WRITE + 1 NUL byte<br/>Does not equal 'WRITE '<br/>Intended: save 1500. Actual: nothing
    O->>User: New balance: 001500.00
```

### Why the data layer has no effect

`DataProgram` declares its operation code as 6 characters, but `Operations` passes the 4-character literal `'READ'` and the 5-character literal `'WRITE'`. `DataProgram` therefore reads past the end of the literal. In this build the extra bytes are NUL (`x'00'`). COBOL pads comparisons with spaces, so neither test matches. These bytes lie outside the literal, so their value is not guaranteed. Only GnuCOBOL 3.2.0 on Windows was tested.

Three checks on scratch copies of the code confirmed this:

| Check | Result |
|---|---|
| Print the received code in hex | `524541440000` (READ) and `575249544500` (WRITE) |
| Set only `STORAGE-BALANCE` to 5000.00, then view | Still shows 1000.00, so storage is not read |
| Same change, with the literals padded to 6 characters | Shows 5000.00, so the length mismatch is the cause |

The fault stays hidden because `FINAL-BALANCE` starts at the same 1000.00, and COBOL keeps `WORKING-STORAGE` values between calls.

## 6. Recovered business rules

Each rule was observed by running the legacy program.

| # | Rule | Source | Kind |
|---|---|---|---|
| R1 | The opening balance is 1,000.00 on every run | operations.cob:8 | Hard-coded |
| R2 | A debit is allowed only if the balance is at least the amount, so 0.00 is reachable | operations.cob:32 | Intended |
| R3 | A refused debit leaves the balance unchanged | operations.cob:36-37 | Intended |
| R4 | Zero amounts are accepted and reported as successful | no check | Implicit |
| R5 | Above 999,999.99 the balance wraps: 1,000.00 + 999,000.00 = 0.00 | operations.cob:24 | Defect |
| R6 | A minus sign is dropped: crediting -100 adds 100, debiting -100 subtracts 100 | operations.cob:7 | Defect |
| R7 | Only the first 8 characters of an amount are used: 100000.55 becomes 100000.50 | operations.cob:22, 30 | Defect |
| R8 | Non-numeric amounts (`abc`, `12x`, `$50`) count as 0.00 with a success message | operations.cob:22, 30 | Defect |
| R9 | Extra decimals are cut, not rounded: 1.999 becomes 1.99 | operations.cob:7 | Implicit |
| R10 | Only the first character of a menu choice counts: `14` views the balance, `41` exits | main.cob:20 | Defect |
| R11 | If input ends without choosing 4, the menu repeats forever | main.cob:11 | Defect |

### Hidden control flow

`operations.cob` nests three operation checks but does not close the first two (lines 16 and 20) with `END-IF`. The final `GOBACK` (line 40) therefore belongs to the `ELSE` branch of the credit check, although its indentation suggests that it always runs. Runtime traces show:

| Path | Reaches `GOBACK` at line 40? |
|---|---|
| View | No, returns at the end of the program |
| Credit | No, returns at the end of the program |
| Debit, accepted or refused | Yes |

Today this does no harm, but a statement added just before `GOBACK` would run only for debits. `data.cob` has the same structure: its `GOBACK` is in the `ELSE` branch of the `READ` check. It is always reached today only because `READ` is never recognised.

## 7. Architectural bottlenecks

| # | Bottleneck | Consequence | Priority |
|---|---|---|---|
| B1 | The data layer has no effect, and the balance exists twice | Adding a file or database to `DataProgram` would silently fail | High |
| B2 | Operation codes are untyped text with no shared definition or error branch | Caused B1, and unknown codes are ignored | High |
| B3 | `Operations` mixes console I/O, rules and state | Rules cannot be tested or reused without a console | High |
| B4 | No overflow or input checks | Money is lost or changed silently (R5 to R8) | High |
| B5 | No persistence | All transactions are lost on exit | High |
| B6 | One hard-coded account, with no identifier | Cannot support several accounts | Medium |
| B7 | Unterminated nested `IF`s | Misleading control flow and risky maintenance | Medium |
| B8 | The money picture is repeated in 4 places with no copybook | A wider balance field needs matching edits in 2 files | Medium |

## 8. Input to the next milestones

- **Milestone 2:** golden-master tests must record the *actual* behaviour, including R5 to R11, before any code changes.
- **Milestone 3:** restructure along B1 to B3, B7 and B8 while keeping the output identical.
- **Milestone 4:** fix the defects as separate, documented behaviour changes, and add persistence.

Repairing the data layer (B1) does not change the visible output, because both copies start at 1,000.00. Milestone 2 confirmed this: a copy with the storage repaired passes all 32 tests. It can therefore be treated as restructuring.
