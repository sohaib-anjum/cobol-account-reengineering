"""Break copies of the source on purpose and check that the tests notice.

'caught' changes must fail the suite. 'same' changes must pass it: they show
that the legacy DataProgram has no effect on the output.
Written for the legacy source; the edits must be updated after refactoring.
"""
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cobol import ROOT, SOURCES, build, load_cases
from run_tests import failures

OPS, MAIN, DATA = "operations.cob", "main.cob", "data.cob"
CHANGES = [
    ("opening balance 1000 -> 1001", "caught", [(OPS, "VALUE 1000.00", "VALUE 1001.00")]),
    ("debit check >= -> >", "caught", [(OPS, ">= AMOUNT", "> AMOUNT")]),
    ("debit check removed", "caught", [(OPS, "IF FINAL-BALANCE >= AMOUNT", "IF 1 = 1")]),
    ("credit subtracts", "caught", [(OPS, "ADD AMOUNT TO", "SUBTRACT AMOUNT FROM")]),
    ("debit adds", "caught", [(OPS, "SUBTRACT AMOUNT FROM", "ADD AMOUNT TO")]),
    ("overflow blocked", "caught", [(OPS, "ADD AMOUNT TO FINAL-BALANCE",
                                     "ADD AMOUNT TO FINAL-BALANCE SIZE ERROR CONTINUE END-ADD")]),
    ("amount becomes signed", "caught", [(OPS, "AMOUNT             PIC 9", "AMOUNT             PIC S9")]),
    ("amount loses decimals", "caught", [(OPS, "AMOUNT             PIC 9(6)V99", "AMOUNT             PIC 9(8)")]),
    ("refusal message changed", "caught", [(OPS, "Insufficient funds", "Not enough funds")]),
    ("menu 2 and 3 swapped", "caught", [(MAIN, "USING 'CREDIT'", "USING 'TEMP  '"),
                                        (MAIN, "USING 'DEBIT '", "USING 'CREDIT'"),
                                        (MAIN, "USING 'TEMP  '", "USING 'DEBIT '")]),
    ("two-digit menu choice", "caught", [(MAIN, "PIC 9 VALUE", "PIC 99 VALUE")]),
    ("exit on invalid choice", "caught", [(MAIN, 'DISPLAY "Invalid choice, please select 1-4."',
                                           "MOVE 'NO' TO CONTINUE-FLAG")]),
    ("stored balance 1000 -> 5000", "same", [(DATA, "VALUE 1000.00", "VALUE 5000.00")]),
    ("DataProgram emptied", "same", [(DATA, "MOVE STORAGE-BALANCE TO BALANCE", "CONTINUE"),
                                     (DATA, "MOVE BALANCE TO STORAGE-BALANCE", "CONTINUE")]),
    ("storage repaired (6-character codes)", "same", [(OPS, "'READ'", "'READ  '"),
                                                      (OPS, "'WRITE'", "'WRITE '")]),
]


def check(change):
    name, expected, edits = change
    with tempfile.TemporaryDirectory() as tmp:
        for source in SOURCES:
            shutil.copy(ROOT / source, tmp)
        for source, old, new in edits:
            path = Path(tmp) / source
            text = path.read_text()
            if old not in text:
                raise SystemExit(f"{name}: text to change not found in {source}")
            path.write_text(text.replace(old, new))
        failed = len(failures(build(Path(tmp) / "mutant.exe", cwd=tmp), load_cases()))
    return name, expected, failed


def main():
    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(check, CHANGES))
    wrong = 0
    for name, expected, failed in results:
        ok = (failed > 0) == (expected == "caught")
        wrong += not ok
        print(f"{'OK ' if ok else 'BAD'}  {name:<38} expected {expected:<7} failing tests: {failed}")
    print(f"\n{len(results) - wrong} of {len(results)} as expected")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
