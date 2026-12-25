# Milestone 3: Core Restructuring and Refactoring

**System:** Account Management System (COBOL)
**Compared with:** git tag `legacy-baseline`
**Rule for this milestone:** change the structure, not the behaviour. All known input and overflow defects are kept until Milestone 4.

## 1. Results

| Check | Legacy | Refactored |
|---|---|---|
| Menu tests matching the legacy output | 32 of 32 | 32 of 32 |
| Direct tests of rules and storage | Not possible | 6 of 6 |
| Tests with runtime checks (`-debug`) | View, credit and debit abort | All pass |
| Statement coverage | 43 of 45 (95.6%) | 66 of 66 (100%) |
| Decision coverage | 14 of 17 (82.4%) | 18 of 18 (100%) |
| Deliberate faults caught | 12 of 12 | 15 of 15 |

The refactored coverage includes the direct tests. The menu tests alone cover 65 of 66 statements and 17 of 18 decisions.

## 2. New architecture

```mermaid
flowchart TD
    U([User at console])
    M["MainProgram (main.cob)<br/>menu and dispatch"]
    O["Operations (operations.cob)<br/>transaction screens"]
    A["AccountRules (account.cob)<br/>business rules, no console I/O"]
    D["DataProgram (data.cob)<br/>the only stored balance"]
    U <--> M
    U <--> O
    M -->|ACCOUNT-REQUEST| O
    O -->|ACCOUNT-REQUEST| A
    A -->|STORAGE-REQUEST| D
```

| Copybook | Purpose |
|---|---|
| `copybooks/money.cpy` | The only definition of a money field |
| `copybooks/account.cpy` | Operation, result, amount and balance shared by the menu, screens and rules |
| `copybooks/storage.cpy` | Request sent to `DataProgram` |

## 3. Refactoring steps

Each commit was checked out separately and passes all 32 menu tests.

| Commit | Change | Smells addressed |
|---|---|---|
| `7e5f330` | Replaced nested `IF`s with `EVALUATE` and named paragraphs | S4, S12 |
| `01ef78c` | Repaired the storage link and removed the second balance | S1, S2, S6, S10, S11 |
| `35d6f4f` | Moved business rules into `AccountRules` | S3, S5, S7 |
| `bb3f545` | Split the menu program into named paragraphs | S3, S10 |

### Example: the storage link

Before, a 4-character literal was passed to a 6-character field, so the request was never recognised:

```cobol
CALL 'DataProgram' USING 'READ', FINAL-BALANCE
```

After, both programs share one record definition, so the sizes cannot differ:

```cobol
SET STORAGE-READ TO TRUE
CALL 'DataProgram' USING STORAGE-REQUEST
```

## 4. Metrics

Legacy values are from [baseline-metrics.json](../milestone-2/baseline-metrics.json) and refactored values from [refactored-metrics.json](refactored-metrics.json).

| Metric | Legacy | Refactored | Reading |
|---|---|---|---|
| Maximum nesting depth | 4 | 1 | Better |
| Unterminated `IF`s | 3 | 0 | Better |
| Console statements in the business rules | 8 | 0 | Better |
| Copies of the stored balance | 2 | 1 | Better |
| Definitions of the money format | 4 | 1 | Better |
| Call sites between programs | 8 | 6 | Better |
| Highest complexity of one routine | 6 | 5 | Slightly better |
| Compiler warnings (`-Wall -Wextra`) | 32 | 27 | Slightly better |
| Programs | 3 | 4 | More parts |
| Routines counted by lizard | 3 | 17 | More, smaller parts |
| Total complexity | 14 | 32 | Higher |
| Code lines (`.cob` files) | 84 | 140 | Higher |

**The increases are a real cost.** lizard adds one to the total for each routine, so 14 of the 18 extra points come from having 14 more routines. The other 4 are additional branches: the rules and the screens now each choose the operation. The code is longer because it uses named paragraphs, named conditions and a separate rules module.

The 27 remaining warnings are all optional `END-...` terminators for single statements. Plain `-Wall` reports none.

## 5. Status of the code smells

| Status | Smells |
|---|---|
| Removed | S1 duplicated state, S2 parameter size, S3 mixed responsibilities, S4 nesting, S6 unreachable code, S10 repeated hard-coded values, S11 repeated money format, S12 redundant copies |
| Partly removed | S5 duplicated logic: both screens still ask for an amount in the same way. S7 missing error branch: `AccountRules` reports unknown operations, but `Operations` and `DataProgram` still ignore them. |
| Kept for Milestone 4 | S8 no overflow check, S9 no input validation. Fixing them changes the behaviour. |

## 6. Design trade-offs

- **One shared request record.** It prevents size mismatches, but `MainProgram` can also see the amount and balance, which it does not need.
- **Storage kept as a separate program.** This adds a call, but Milestone 4 can add a file by changing `DataProgram` without touching the rules or screens.
- **Operation chosen in three places.** The menu, screens and rules each select on it. This is the price of separating them.

## 7. Limits

- All results are for GnuCOBOL 3.2.0 on Windows.
- "Same behaviour" means identical output for the 32 recorded cases, not for every possible input.
- Execution time and memory use were not measured.

## 8. How to run

```text
tools\build.cmd
tools\run.cmd
python tests/run_tests.py
python tests/run_tests.py --debug
python tests/coverage.py
python tests/mutation_check.py
```
