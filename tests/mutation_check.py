"""Break copies of the source on purpose and check that the tests notice.

The edits match the current source. The legacy version is in the git history.
"""
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cobol import ROOT, SOURCES, build, load_cases
from run_tests import failures

OPS, MAIN, RULES, DATA = "operations.cob", "main.cob", "account.cob", "data.cob"
MONEY = "copybooks/money.cpy"
CHANGES = [
    ("opening balance 1000 -> 1001", "caught", [(DATA, "AS 1000.00", "AS 1001.00")]),
    ("debit check >= -> >", "caught", [(RULES, ">= ACCOUNT-AMOUNT", "> ACCOUNT-AMOUNT")]),
    ("debit check removed", "caught", [(RULES, "IF ACCOUNT-BALANCE >= ACCOUNT-AMOUNT", "IF 1 = 1")]),
    ("credit subtracts", "caught", [(RULES, "ADD ACCOUNT-AMOUNT TO", "SUBTRACT ACCOUNT-AMOUNT FROM")]),
    ("debit adds", "caught", [(RULES, "SUBTRACT ACCOUNT-AMOUNT FROM", "ADD ACCOUNT-AMOUNT TO")]),
    ("overflow blocked", "caught", [(RULES, "ADD ACCOUNT-AMOUNT TO ACCOUNT-BALANCE",
                                     "ADD ACCOUNT-AMOUNT TO ACCOUNT-BALANCE\n"
                                     "               SIZE ERROR CONTINUE END-ADD")]),
    ("amounts become signed", "caught", [(MONEY, "PIC 9(6)", "PIC S9(6)")]),
    ("amounts lose decimals", "caught", [(MONEY, "PIC 9(6)V99", "PIC 9(8)")]),
    ("refusal message changed", "caught", [(OPS, "Insufficient funds", "Not enough funds")]),
    ("menu 2 and 3 swapped", "caught", [(MAIN, "SET OP-CREDIT", "SET OP-TEMP"),
                                        (MAIN, "SET OP-DEBIT", "SET OP-CREDIT"),
                                        (MAIN, "SET OP-TEMP", "SET OP-DEBIT")]),
    ("two-digit menu choice", "caught", [(MAIN, "PIC 9 VALUE", "PIC 99 VALUE")]),
    ("exit on invalid choice", "caught", [(MAIN, 'DISPLAY "Invalid choice, please select 1-4."',
                                           "SET SESSION-ENDED TO TRUE")]),
    ("storage never saves", "caught", [(DATA, "MOVE STORAGE-BALANCE TO SAVED-BALANCE", "CONTINUE")]),
    ("storage never reads", "caught", [(DATA, "MOVE SAVED-BALANCE TO STORAGE-BALANCE", "CONTINUE")]),
    ("refused debit still accepted", "caught", [(RULES, "SET RESULT-REFUSED TO TRUE", "CONTINUE")]),
]


def check(change):
    name, expected, edits = change
    with tempfile.TemporaryDirectory() as tmp:
        for source in SOURCES:
            shutil.copy(ROOT / source, tmp)
        shutil.copytree(ROOT / "copybooks", Path(tmp) / "copybooks")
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
