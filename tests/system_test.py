"""Tests across several runs: saved account, damaged files, export and prompts."""
import csv
import io
import itertools
import json
import os
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cobol import EXPORT, ROOT, build, environment

GOOD = ["2026-01-01T10:00:00 CREDIT 00010050 00110050",
        "2026-01-01T10:05:00 DEBIT  00005000 00105050"]


class Session:
    """The two programs sharing one account file."""
    trace_folder = None  # set by coverage.py
    runs = itertools.count()

    def __init__(self, folder, bank, export):
        self.file, self.bank, self.exporter = Path(folder) / "account.dat", bank, export

    def run(self, *lines):
        return self._run([str(self.bank)], "".join(x + "\n" for x in lines)).stdout

    def export(self, *args):
        return self._run([str(self.exporter), *args], "")

    def _run(self, command, text):
        env = environment(ACCOUNT_FILE=str(self.file))
        if self.trace_folder:
            log = Path(self.trace_folder) / f"system{next(self.runs)}.trc"
            env.update(COB_SET_TRACE="Y", COB_TRACE_FILE=str(log))
        return subprocess.run(command, input=text, capture_output=True, text=True, timeout=10,
                              env=env)


def survives_restart(s):
    s.run("2", "500.25", "3", "100", "4")
    assert "Current balance: 001400.25" in s.run("1", "4")
    assert "New balance: 001400.24" in s.run("3", "0.01", "4")
    assert "Current balance: 001400.24" in s.run("1", "4")


def only_accepted_transactions_saved(s):
    s.run("1", "3", "5000", "2", "abc", "2", "999999.99", "4")
    assert not s.file.exists()
    s.run("2", "1", "4")
    assert len(s.file.read_text().splitlines()) == 1


def reads_existing_file(s):
    s.file.write_text("\n".join(GOOD) + "\n")
    assert "Current balance: 001050.50" in s.run("1", "4")


def damaged_files_refused(s):
    damaged = {
        "changed balance": [GOOD[0], GOOD[1].replace("00105050", "00905050")],
        "changed amount": [GOOD[0].replace("00010050", "00010051"), GOOD[1]],
        "missing line": [GOOD[1]],
        "letters in amount": [GOOD[0].replace("00010050", "0001OO50")],
        "unknown type": [GOOD[0].replace("CREDIT", "BONUS ")],
        "cut line": [GOOD[0][:30]],
        "long line": [GOOD[0] + "9"],
        "empty line": [GOOD[0], "", GOOD[1]],
        "overdrawn": ["2026-01-01T10:00:00 DEBIT  00200000 00100000"],
        "over the limit": ["2026-01-01T10:00:00 CREDIT 99999999 00099999"],
    }
    for name, lines in damaged.items():
        content = "\n".join(lines) + "\n"
        s.file.write_text(content)
        out = s.run("1", "2", "5", "3", "5", "4")
        assert out.count("Account file cannot be read or saved") == 3, name
        assert "balance:" not in out, name
        assert s.file.read_text() == content, name
        export = s.export("json")
        assert export.returncode == 1 and export.stdout == "", name


def unusable_path_reported(s):
    s.file.mkdir()
    out = s.run("1", "2", "5", "4")
    assert out.count("Account file cannot be read or saved") == 2 and "balance:" not in out


def unwritable_file_reported(s):
    s.file.write_text("\n".join(GOOD) + "\n")
    os.chmod(s.file, 0o444)
    try:
        out = s.run("2", "5", "1", "4")
    finally:
        os.chmod(s.file, 0o666)
    assert "cannot be read or saved" in out and "Amount credited" not in out
    assert "Current balance: 001050.50" in out


def export_json(s):
    s.file.write_text("\n".join(GOOD) + "\n")
    data = json.loads(s.export("json").stdout)
    assert data == {"balance": 1050.5, "transactions": [
        {"time": "2026-01-01T10:00:00", "type": "CREDIT", "amount": 100.5, "balance": 1100.5},
        {"time": "2026-01-01T10:05:00", "type": "DEBIT", "amount": 50, "balance": 1050.5}]}


def export_csv(s):
    s.file.write_text("\n".join(GOOD) + "\n")
    rows = list(csv.reader(io.StringIO(s.export("csv").stdout)))
    assert rows == [["time", "type", "amount", "balance"],
                    ["2026-01-01T10:00:00", "CREDIT", "100.50", "1100.50"],
                    ["2026-01-01T10:05:00", "DEBIT", "50.00", "1050.50"]]


def export_new_account(s):
    assert json.loads(s.export("json").stdout) == {"balance": 1000, "transactions": []}
    assert s.export("csv").stdout == "time,type,amount,balance\n"


def export_needs_format(s):
    for args in ([], ["xml"]):
        result = s.export(*args)
        assert result.returncode == 2 and "Usage" in result.stderr and not result.stdout


def last_line_without_line_break(s):
    assert "New balance: 001005.00" in s._run([str(s.bank)], "2\n5").stdout
    assert "Current balance: 001005.00" in s._run([str(s.bank)], "1").stdout


def prompts_appear_before_input(s):
    with subprocess.Popen([str(s.bank)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
                          env=environment(ACCOUNT_FILE=str(s.file))) as p:
        timer = threading.Timer(5, p.kill)
        timer.start()
        for prompt, answer in (("Enter your choice", "2"), ("Enter credit", "5"),
                               ("Enter your choice", "4")):
            line = p.stdout.readline()
            while line and prompt not in line:
                line = p.stdout.readline()
            assert line, f"no prompt: {prompt}"
            p.stdin.write(answer + "\n")
            p.stdin.flush()
        timer.cancel()


TESTS = [survives_restart, only_accepted_transactions_saved, reads_existing_file,
         damaged_files_refused, unusable_path_reported, unwritable_file_reported, export_json, export_csv,
         last_line_without_line_break, export_new_account, export_needs_format, prompts_appear_before_input]


def build_export(flags=(), suffix=".exe"):
    return build(ROOT / "build" / "test" / f"accountexport{suffix}", flags, sources=EXPORT)


def run_system_tests(bank, export):
    """Print one line per test and return the number of failures."""
    def attempt(test):
        with tempfile.TemporaryDirectory() as folder:
            try:
                test(Session(folder, bank, export))
                return f"PASS  {test.__name__}"
            except Exception as error:  # a crash is a failure too
                return f"FAIL  {test.__name__} {type(error).__name__} {error}"
    with ThreadPoolExecutor(4) as pool:
        lines = list(pool.map(attempt, TESTS))
    print("\n".join(lines))
    return sum(line.startswith("FAIL") for line in lines)
