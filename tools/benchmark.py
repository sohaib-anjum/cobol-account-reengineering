"""Compare run time and peak memory of the legacy, refactored and final versions.

python tools/benchmark.py [output.json]
"""
import ctypes
import ctypes.wintypes as w
import json
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from cobol import SOURCES, cobc, environment  # noqa: E402

VERSIONS = {  # name: git version, source files
    "Legacy": ("legacy-baseline", ["main.cob", "operations.cob", "data.cob"]),
    "Refactored": ("75f51a2", ["main.cob", "operations.cob", "account.cob", "data.cob"]),
    "Final": ("HEAD", SOURCES),
}
LOADS = {"start, view, exit": ["1", "4"],
         "500 transactions": ["2", "5", "3", "5"] * 250 + ["1", "4"]}
ROUNDS = 9


class Counters(ctypes.Structure):
    _fields_ = [("cb", w.DWORD), ("faults", w.DWORD)] + [
        (n, ctypes.c_size_t) for n in ("peak_working_set", "working_set", "a", "b", "c", "d",
                                       "pagefile", "peak_pagefile")]


def build_version(version, sources, folder):
    folder.mkdir()
    names = subprocess.run(["git", "ls-tree", "-r", "--name-only", version], cwd=ROOT,
                           capture_output=True, text=True, check=True).stdout.split()
    for name in names:
        if name in sources or name.startswith("copybooks/"):
            (folder / name).parent.mkdir(exist_ok=True)
            (folder / name).write_bytes(subprocess.run(["git", "show", f"{version}:{name}"], cwd=ROOT,
                                                       capture_output=True, check=True).stdout)
    include = ["-I", "copybooks"] if (folder / "copybooks").exists() else []
    result = cobc(["-x", *include, *sources, "-o", "bank.exe"], folder)
    if result.returncode:
        sys.exit(result.stderr)
    return folder / "bank.exe"


def measure(exe, lines):
    """Return milliseconds and peak memory in MB for one run with a new account."""
    account = exe.parent / "account.dat"
    account.unlink(missing_ok=True)
    start = time.perf_counter()
    p = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         env=environment(ACCOUNT_FILE=str(account)))
    out = p.communicate("".join(x + "\n" for x in lines).encode())[0]
    elapsed = (time.perf_counter() - start) * 1000
    assert p.returncode == 0 and b"Current balance: 001000.00" in out
    c = Counters(cb=ctypes.sizeof(Counters))
    if not ctypes.windll.psapi.GetProcessMemoryInfo(w.HANDLE(int(p._handle)), ctypes.byref(c), c.cb):
        raise ctypes.WinError()
    return elapsed, c.peak_working_set / 2**20


def main():
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        exes = {n: build_version(v, s, Path(tmp) / n) for n, (v, s) in VERSIONS.items()}
        for load, lines in LOADS.items():
            samples = {v: [] for v in exes}
            for _ in range(ROUNDS):  # alternate versions so that system noise is shared
                for version, exe in exes.items():
                    samples[version].append(measure(exe, lines))
            for version, runs in samples.items():
                times = [t for t, _ in runs]
                results.setdefault(load, {})[version] = {
                    "median_ms": round(statistics.median(times), 1),
                    "min_ms": round(min(times), 1), "max_ms": round(max(times), 1),
                    "peak_memory_mb": round(statistics.median(m for _, m in runs), 2)}
    print("| Load | Version | Median ms | Min-max ms | Peak memory MB |\n|---|---|---|---|---|")
    for load, versions in results.items():
        for v, r in versions.items():
            print(f"| {load} | {v} | {r['median_ms']} | {r['min_ms']}-{r['max_ms']} | {r['peak_memory_mb']} |")
    if len(sys.argv) > 1:
        info = {"rounds": ROUNDS, "system": platform.platform(), "results": results}
        Path(sys.argv[1]).write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    main()
