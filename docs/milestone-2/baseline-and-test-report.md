# Milestone 2: Code Smell Audit and Characterization Tests

- **System:** Account Management System (COBOL)
- **Baseline:** git tag `legacy-baseline`. No `.cob` file was changed in this milestone.
- **Tools:** GnuCOBOL 3.2.0, lizard 1.26.2, Python 3.14

## 1. Results

| Check | Result |
|---|---|
| Characterization tests | 32 of 32 pass |
| Statement coverage | 43 of 45 (95.6%) |
| Decision coverage | 14 of 17 (82.4%) |
| Deliberate faults caught | 12 of 12 |
| Changes that should not affect output | 3 of 3 pass all tests |

The two statements and three decisions not covered cannot be reached from the menu (section 4).

## 2. Baseline metrics

Produced by `python tools/metrics.py` and stored in [baseline-metrics.json](baseline-metrics.json).

| Metric | main.cob | operations.cob | data.cob |
|---|---|---|---|
| Physical lines | 36 | 40 | 23 |
| Code lines | 33 | 34 | 17 |
| Routines | 1 | 1 | 1 |
| Cyclomatic complexity | 6 | 5 | 3 |
| Maximum nesting depth | 2 | 4 | 2 |
| Call sites (outgoing) | 3 | 5 | 0 |
| Different programs called | 1 | 1 | 0 |
| Console statements | 11 | 8 | 0 |
| Compiler warnings (`-Wall -Wextra`) | 14 | 17 | 1 |
| Unterminated `IF`s | 0 | 2 | 1 |

lizard counts one for each routine plus one for each `IF`, `UNTIL` and `WHEN`, but not `WHEN OTHER`. A manual count gave the same complexity values.

**Reading the numbers:** complexity is already low because the program is small. The structural problems show up elsewhere: each file is a single routine, `operations.cob` is nested four levels deep, and the business module contains 8 console statements. Refactoring should be judged on those measures, not on complexity alone.

## 3. Code smells

| # | Smell | Location | Effect |
|---|---|---|---|
| S1 | Duplicated state | operations.cob:8, data.cob:6 | The balance exists twice, which hides S2 |
| S2 | Mismatched parameter size | operations.cob:17, 23, 25, 31, 34; data.cob:10 | `READ` and `WRITE` are never recognised |
| S3 | Mixed responsibilities | operations.cob:16-38 | Console I/O, rules and state in one routine |
| S4 | Deep nesting, unterminated `IF`s | operations.cob:16, 20; data.cob:16 | Misleading control flow |
| S5 | Duplicated logic | operations.cob:21-26 and 29-35 | Prompt, read, calculate, write and display repeated |
| S6 | Unreachable code | data.cob:17, 20 | Never executed, because of S2 |
| S7 | Missing error branch | operations.cob:28, data.cob:19 | Unknown operations are ignored |
| S8 | No overflow check | operations.cob:24 | Balance wraps to 0.00 |
| S9 | No input validation | operations.cob:22, 30; main.cob:20 | Bad input is changed or treated as zero |
| S10 | Hard-coded values | operations.cob:8, data.cob:6; operation codes | Same facts repeated in several files |
| S11 | Repeated money picture | operations.cob:7, 8; data.cob:6, 11 | No shared copybook |
| S12 | Redundant copies | operations.cob:14, data.cob:14 | Parameters copied for no purpose |

The code contains no `GO TO` or `ALTER` statements.

## 4. Characterization tests

Each case in [cases.json](../../tests/cases.json) types a series of inputs into the program. The runner compares **all** screen output and the exit code with a recorded file in [tests/golden/](../../tests/golden/). The files record what the legacy program does, **including its defects**. They are not a statement of correct behaviour.

| Area | Rules from Milestone 1 | Cases |
|---|---|---|
| Normal use and state between calls | R1 | 5 |
| Debit limits | R2, R3 | 4 |
| Zero amounts | R4 | 2 |
| Maximum balance and overflow | R5 | 3 |
| Negative amounts | R6 | 2 |
| Long amounts | R7 | 3 |
| Non-numeric and blank amounts, comma | R8 | 5 |
| Extra decimals | R9 | 2 |
| Menu input | R10 | 2 |
| Input ends without exit | R11 | 4 |

The last four cases cannot prove an endless loop. They show that the program is still printing after 2,000 lines. The source explains why: once input has ended, nothing can set `CONTINUE-FLAG` to `NO`.

Recording is refused if the COBOL source differs from `legacy-baseline`, so refactored code cannot overwrite the reference by accident.

### Coverage

`python tests/coverage.py` runs every case on a build with GnuCOBOL's runtime trace. That build also matched all 32 golden files. Decisions are the true and false outcomes of each `IF`, plus each menu branch.

| File | Statements | Decisions | Not covered |
|---|---|---|---|
| main.cob | 18 of 18 | 5 of 5 | None |
| operations.cob | 21 of 21 | 7 of 8 | Line 28 false: an unknown operation, which the menu never sends |
| data.cob | 4 of 6 | 2 of 4 | Lines 17 and 20, and the true outcomes of lines 16 and 19: unreachable because of S2 |

### Can the tests detect faults?

`python tests/mutation_check.py` makes one deliberate change at a time to a copy of the source and runs all the tests.

| Deliberate fault | Failing tests |
|---|---|
| Opening balance 1000 to 1001 | 30 |
| Debit check `>=` to `>` | 2 |
| Debit check removed | 3 |
| Credit subtracts | 14 |
| Debit adds | 7 |
| Overflow blocked | 2 |
| Amount becomes signed | 2 |
| Amount loses its decimals | 12 |
| Refusal message changed | 3 |
| Menu options 2 and 3 swapped | 27 |
| Two-digit menu choice | 1 |
| Exit on invalid choice | 5 |

Three further changes caused no failures, as expected: setting the stored balance to 5000.00, emptying `DataProgram`, and repairing its operation codes. The first two confirm that `DataProgram` has no effect. The third shows that it can be repaired in Milestone 3 without changing the output.

## 5. Limits

- All results are for GnuCOBOL 3.2.0 on Windows. No other compiler or platform was tested.
- The tests use the menu only. They do not call `Operations` or `DataProgram` directly.
- The 12 faults are a chosen sample, not every possible fault.

## 6. How to run

These results belong to the legacy code. To reproduce them, first run `git checkout c9fab01`, the last commit before the COBOL code was changed.

```text
python -m pip install lizard
python tests/run_tests.py
python tests/coverage.py
python tests/mutation_check.py
python tools/metrics.py
```
