# Account Management System: Reengineering Project

A Software Reengineering course project (KIET, Fall 2026) by Sohaib Anjum. It takes a small COBOL banking program through reverse engineering, testing, refactoring and modernization.

**Main finding:** the original program looked correct, but its storage module never recognised a single request. A second copy of the balance hid the fault.

| | Original | Final |
|---|---|---|
| Balance survives a restart | No | Yes |
| Credit 999,000 to a balance of 1,000 | Balance becomes 0.00 | Refused |
| Invalid amounts | Changed silently | Rejected |
| Business rules mixed with console code | Yes | No |
| Export | None | JSON and CSV |

## Build and run

Requires Windows and [GnuCOBOL 3.2](https://www.arnoldtrembley.com/GnuCOBOL.htm) in `C:\GnuCOBOL32`. If it is in another folder, set `COBOL_HOME`.

```text
tools\build.cmd
tools\run.cmd
tools\export.cmd json
```

The account is saved in `data\account.dat`.

## Test

Requires Python 3. The metrics script also needs `pip install lizard`.

```text
python tests/run_tests.py
python tests/coverage.py
python tests/mutation_check.py
```

## Modules

| File | Purpose |
|---|---|
| `main.cob` | Menu |
| `console.cob` | Reads typed lines and detects the end of the input |
| `operations.cob` | Transaction screens |
| `amount.cob` | Checks typed amounts |
| `account.cob` | Business rules, without console input or output |
| `data.cob` | Stores the balance in a journal file |
| `export.cob` | Separate program that prints JSON or CSV |

## Reports

1. [Architecture recovery](docs/milestone-1/architecture-recovery-report.md)
2. [Baseline metrics and tests](docs/milestone-2/baseline-and-test-report.md)
3. [Refactoring](docs/milestone-3/refactoring-report.md)
4. [Modernization and final evaluation](docs/milestone-4/final-evaluation.md)

## Credits

Based on [continuous-copilot/modernize-legacy-cobol-app](https://github.com/continuous-copilot/modernize-legacy-cobol-app), used under the [MIT License](LICENSE). The original code is at the git tag `legacy-baseline`. Claude Code, an AI assistant, was used for analysis, code, tests and documentation.
