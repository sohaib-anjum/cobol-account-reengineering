"""Break copies of the source on purpose and check that the tests notice.

The edits match the current source. The legacy version is in the git history.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cobol import CACHE, ROOT

MAIN, OPS, RULES, DATA = "main.cob", "operations.cob", "account.cob", "data.cob"
AMOUNT, CONSOLE, EXPORTER, MONEY = "amount.cob", "console.cob", "export.cob", "copybooks/money.cpy"
CHANGES = [
    ("opening balance 1000 -> 1001", DATA, "AS 1000.00", "AS 1001.00"),
    ("debit check >= -> >", RULES, ">= ACCOUNT-AMOUNT", "> ACCOUNT-AMOUNT"),
    ("debit check removed", RULES, "IF ACCOUNT-BALANCE >= ACCOUNT-AMOUNT", "IF 1 = 1"),
    ("credit adds a fixed amount", RULES, "ADD ACCOUNT-AMOUNT TO", "ADD 1 TO"),
    ("limit saved anyway", RULES, "SET RESULT-LIMIT TO TRUE", "PERFORM SAVE-BALANCE"),
    ("storage failure ignored", RULES, "SET RESULT-NO-FILE TO TRUE", "CONTINUE"),
    ("money loses decimals", MONEY, "PIC 9(6)V99", "PIC 9(8)"),
    ("refusal message changed", OPS, "Insufficient funds", "Not enough funds"),
    ("invalid amount accepted", OPS, "IF AMOUNT-VALID", "IF 1 = 1"),
    ("menu opens wrong screen", MAIN, "SET OP-CREDIT", "SET OP-DEBIT"),
    ("end of input ignored", CONSOLE, "SET CONSOLE-ENDED TO TRUE", "CONTINUE"),
    ("last line dropped", CONSOLE, "AND CONSOLE-TEXT = SPACES", "AND 1 = 1"),
    ("minus sign allowed", AMOUNT, '"0123456789."', '"0123456789.-"'),
    ("malformed numbers allowed", AMOUNT, "TRIM(CLEAN-TEXT)) = 0", "TRIM(CLEAN-TEXT)) >= 0"),
    ("extra decimals cut", AMOUNT, "IF AMOUNT-VALUE = EXACT-VALUE", "IF 1 = 1"),
    ("long text allowed", AMOUNT, "AS 20.", "AS 80."),
    ("damaged end of file accepted", DATA, "IF NOT JOURNAL-AT-END", "IF 1 = 2"),
    ("balance chain not checked", DATA, "IF STORAGE-BALANCE NOT = JOURNAL-BALANCE", "IF 1 = 2"),
    ("overdrawn entry accepted", DATA, "AND JOURNAL-AMOUNT <= STORAGE-BALANCE", ""),
    ("file overwritten, not extended", DATA, "OPEN EXTEND", "OPEN OUTPUT"),
    ("failed save not reported", DATA, """           ELSE
               SET STORAGE-FAILED TO TRUE
           END-IF.

       BUILD-ENTRY""", """           END-IF.

       BUILD-ENTRY"""),
    ("JSON separator missing", EXPORTER, '"   ,{"', '"    {"'),
    ("export of damaged file", EXPORTER, "IF STORAGE-OK", "IF 1 = 1"),
]


def check(number):
    name, source, old, new = CHANGES[number]
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "src"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "build", "docs", "data"))
        path = copy / source
        text = path.read_text()
        if old not in text:
            return name, "text to change not found"
        path.write_text(text.replace(old, new))
        run = subprocess.run([sys.executable, "tests/run_tests.py"], cwd=copy,
                             env={**os.environ, "COBOL_CACHE": str(CACHE)}, capture_output=True, text=True, timeout=120)
        if "passed:" not in run.stdout:
            return name, "did not build"
        return name, len(re.findall("^FAIL ", run.stdout, re.M))


def main():
    """Optional arguments 'part parts' run a share of the changes, e.g. 1 2."""
    part, parts = map(int, sys.argv[1:3]) if len(sys.argv) > 2 else (1, 1)
    numbers = range(part - 1, len(CHANGES), parts)
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(check, numbers))
    missed = 0
    for name, failed in results:
        caught = isinstance(failed, int) and failed > 0
        missed += not caught
        print(f"{'CAUGHT' if caught else 'MISSED'}  {name:<34} failing tests: {failed}")
    print(f"\n{len(results) - missed} of {len(results)} caught")
    sys.exit(bool(missed))


if __name__ == "__main__":
    main()
