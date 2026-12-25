# Milestone 4: Modernization and Final Evaluation

**System:** Account Management System (COBOL)
**Compared:** legacy (`legacy-baseline`), refactored (`75f51a2`, end of Milestone 3) and final

## 1. What was added and fixed

| Commit | Change | Findings addressed |
|---|---|---|
| `8863733` | The balance is kept in a journal file and survives a restart | B5 |
| `bf1d77f` | Credits above the maximum balance are refused | R5, S8 |
| `db9486d` | Invalid amounts are rejected instead of altered | R6, R7, R8, R9, S9 |
| `88a62e5` | Menu choices must match exactly, and the program stops when input ends | R10, R11, S9 |
| `e0ba028` | The account can be exported as JSON or CSV | Modern extension |

`8863733` did not change any screen output: all 33 legacy recordings still matched.

### Behaviour before and after

| Input | Legacy | Final |
|---|---|---|
| Credit 999000 to 1,000.00 | Balance becomes 0.00 | Refused, balance unchanged |
| Credit 100000.55 | Credits 100000.50 | Credits 100000.55 |
| Credit -100 | Adds 100 | Rejected |
| Credit `abc` or a blank line | "Amount credited", adds 0.00 | Rejected |
| Credit 1.999 | Adds 1.99 | Rejected |
| Credit 1,000 | Adds 1000.00 | Rejected, digits and one point only |
| Menu choice `1.` or `14` | Opens option 1 | Invalid choice |
| Input ends without 4 | Menu repeats without end | Program closes |
| Restart | Balance returns to 1,000.00 | Balance is kept |

Zero amounts are still accepted, because the project's own `TESTPLAN.md` lists them as valid (TC-2.2 and TC-3.3).

**One change removes something that worked:** `1,000` was read as 1000.00 and is now rejected. A strict format was chosen so that a typing mistake is never guessed at.

## 2. Final architecture

```mermaid
flowchart TD
    U([User at console])
    M["MainProgram<br/>menu"]
    C["ReadConsole<br/>reads a line, detects end of input"]
    O["Operations<br/>transaction screens"]
    P["ParseAmount<br/>checks typed amounts"]
    A["AccountRules<br/>business rules"]
    D["DataProgram<br/>balance and journal"]
    J[("account.dat<br/>journal")]
    X["AccountExport<br/>separate program"]
    F["JSON or CSV"]
    U --> C
    M --> C
    M --> O
    O --> C
    O --> P
    O --> A
    A --> D
    D <--> J
    X --> D
    X -->|reads rows| J
    X --> F
```

### The journal

Each accepted transaction adds one line. The last line holds the current balance, so the balance and the history cannot disagree.

```text
2026-12-26T01:08:14 CREDIT 10000055 10100055
2026-12-26T01:08:14 DEBIT  00005000 10095055
```

The fields are time, type, amount and new balance. Amounts are in cents. When the file is read, every line must follow from the balance before it. If a line does not, the program refuses to work with the file and does not change it.

## 3. Test results

| Check | Legacy | Refactored | Final |
|---|---|---|---|
| Menu cases | 33 recorded | 32 of 32 | 33 of 33 |
| Direct module tests | Not possible | 6 of 6 | 23 of 23 |
| System tests (restart, damaged files, export) | Not applicable | Not applicable | 12 of 12 |
| Tests with `-debug` runtime checks | View, credit and debit abort | All pass | All pass |
| Statement coverage | 95.6% | 100% | 99.0% (193 of 195) |
| Decision coverage | 82.4% | 100% | 97.2% (70 of 72) |
| Deliberate faults caught | 12 of 12 | 15 of 15 | 23 of 23 |

Of the 33 menu cases, **13 still match the legacy recording exactly** and 20 were changed on purpose. Each changed case states its reason in `tests/cases.json`. The legacy recordings are kept, and a case cannot be marked as changed if its output still matches the legacy one. Case 33 came from a manual session in which a 50-digit credit was accepted. It was recorded on the legacy code before the fix.

The two statements not covered report a disk error during a write (`data.cob:89` and `data.cob:93`). That error was not simulated.

## 4. Complexity

| Metric | Legacy | Refactored | Final |
|---|---|---|---|
| Highest complexity of one routine | 6 | 5 | 5 |
| Maximum nesting depth | 4 | 1 | 2 |
| Unterminated `IF`s | 3 | 0 | 0 |
| Console statements in the business rules | 8 | 0 | 0 |
| Compiler warnings, `-Wall` | 0 | 0 | 0 |
| Compiler warnings, `-Wall -Wextra` | 32 | 27 | 47 |
| Source files (`.cob`) | 3 | 4 | 7 |
| Routines counted by lizard | 3 | 17 | 39 |
| Total complexity | 14 | 32 | 90 |
| Code lines (`.cob` files) | 84 | 140 | 411 |

The final version is larger because it does more: validation, a checked journal file and an export program. The complexity of any single routine did not rise. All 47 optional warnings are about `END-...` terminators on single statements.

## 5. Run time and memory

Medians of 9 runs on Windows 10, alternating the versions.

| Load | Measure | Legacy | Refactored | Final |
|---|---|---|---|---|
| Start, view, exit | Time (ms) | 42.1 | 41.1 | 42.1 |
| Start, view, exit | Peak memory (MB) | 6.83 | 6.83 | 6.89 |
| 500 transactions | Time (ms) | 46.4 | 48.1 | 4,657.6 |
| 500 transactions | Peak memory (MB) | 6.88 | 6.87 | 7.02 |

**The final version is much slower for transactions, at about 9 ms each.** The legacy version kept the balance only in memory. The final version opens, writes and closes the journal for every transaction before confirming it, so a confirmed transaction is already in the file. A separate test showed that writing is the main cost: 100 views of a journal with 800 entries took 101 ms, about 1 ms each. The delay is small for a person typing, but it would matter for bulk processing.

## 6. Trade-offs

- **Journal instead of a single saved balance.** It keeps the history and exposes damage, but reading takes longer as the file grows.
- **Strict input instead of forgiving input.** Nothing is guessed, but `1,000` must be typed as `1000`.
- **Separate export program.** The menu is unchanged, but the export program also reads the journal format. Both share the same copybooks.

## 7. Limits

- Tested only with GnuCOBOL 3.2.0 on Windows 10.
- There is still one account, with no login.
- Two copies running at the same time on one file were not tested, and the program does not lock the file.
- The journal is plain text. A consistent forgery would not be detected.
- `Operations` and `DataProgram` report unknown operations, but the menu can never send one.

## 8. How to run

```text
tools\build.cmd
tools\run.cmd
tools\export.cmd json
tools\export.cmd csv
python tests/run_tests.py
python tests/run_tests.py --debug
python tests/coverage.py
python tests/mutation_check.py
python tools/metrics.py
python tools/benchmark.py
```

The account is saved in `data\account.dat`. Delete that file to start again with 1,000.00.
