# Defense Notes

Study notes for the live demo and questions. All figures come from the milestone reports.

## Five-minute demo

Run everything from the `account-system` folder. Delete `data\account.dat` first to start at 1,000.00.

1. **Show the original bug** (build it before the session, see below): credit `999000`, and the balance becomes 0.00.
2. **Show the fix:** `tools\run.cmd`, credit `999000`. It is refused and the balance is unchanged.
3. **Show strict input:** credit `abc`, then `-100`, then `100000.55`. Only the last is accepted, with its exact cents.
4. **Show persistence:** exit, run again and view the balance.
5. **Show the export:** `tools\export.cmd json`.
6. **Show the safety net:** `python tests/run_tests.py`.

To prepare the original version in a separate folder:

```text
git worktree add ..\legacy-demo legacy-baseline
cd ..\legacy-demo
C:\GnuCOBOL32\set_env.cmd cobc -x main.cob operations.cob data.cob -o legacy.exe
C:\GnuCOBOL32\set_env.cmd .\legacy.exe
```

## Trace one credit through the code

1. `main.cob`, `READ-CHOICE`: gets `2` from `ReadConsole`.
2. `main.cob`, `HANDLE-CHOICE`: sets `OP-CREDIT` and calls `Operations`.
3. `operations.cob`, `CREDIT-SCREEN`: asks for the amount.
4. `operations.cob`, `REQUEST-WITH-AMOUNT`: `ParseAmount` checks the text. If it is valid, `AccountRules` is called.
5. `account.cob`, `CREDIT-ACCOUNT`: loads the balance, adds the amount and checks for overflow.
6. `data.cob`, `APPEND-ENTRY`: writes one journal line.
7. `operations.cob`, `CREDIT-SCREEN`: shows the new balance.

## Likely questions

**What was the most important thing you found?**
The storage module did nothing. `Operations` passed `'READ'` (4 characters) to a 6-character field. The two extra bytes were NUL, not spaces, so the comparison failed. `'WRITE'` failed in the same way.

**Then why did the program seem to work?**
`Operations` had its own balance that also started at 1000.00, and COBOL keeps `WORKING-STORAGE` between calls.

**How did you prove it?**
I changed only the stored balance to 5000, and the program still showed 1000. I also printed the received bytes in hex: `524541440000`.

**Why did your tests record wrong behaviour?**
They are characterization tests. In Milestone 3 they proved that refactoring changed nothing. Bugs were fixed later, as separate commits with a stated reason.

**Why did total complexity go up?**
It counts at least one per routine, and there are now 39 routines instead of 3. The program also does more. The highest complexity of one routine went from 6 to 5.

**Why is the final version slower?**
It writes every transaction to disk before confirming it, at about 9 ms each. The legacy version saved nothing.

**Why a journal and not just the balance?**
One line holds both the transaction and the new balance, so they cannot disagree. Each line is checked against the one before, so damage is detected.

**Why is coverage not 100%?**
Two statements handle a disk error during a write. I did not simulate that error.

**Where is the Horseshoe Model?**
Milestone 1 is reverse engineering, Milestones 2 and 3 are restructuring with a safety net, and Milestone 4 is forward engineering.

**What would you do next?**
Lock the file so that two copies cannot use it together, and support several accounts.

## Terms to know

| Term | Meaning |
|---|---|
| `PIC 9(6)V99` | Six digits and two decimals, no sign, with an implied decimal point |
| `COPY` / copybook | Inserts a shared definition, like `#include` |
| Level 88 | A named condition, such as `OP-CREDIT` |
| `LINKAGE SECTION` | Parameters received from the caller |
| `ON SIZE ERROR` | Runs when a result does not fit the field |
| `EVALUATE` | COBOL's switch statement |
| Golden master | Recorded output that later runs are compared with |
