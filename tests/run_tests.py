"""Golden-master tests: compare the program's full output with recorded output.

python tests/run_tests.py            build the current source and test it
python tests/run_tests.py --record   record golden files (legacy baseline only)
"""
import difflib
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from cobol import GOLDEN, ROOT, SOURCES, build, golden_path, load_cases, run_case


def failures(exe, cases):
    with ThreadPoolExecutor(4) as pool:
        outputs = list(pool.map(lambda c: run_case(exe, c), cases))
    return [(c, golden_path(c).read_text(encoding="utf-8"), out)
            for c, out in zip(cases, outputs)
            if golden_path(c).read_text(encoding="utf-8") != out]


def record(exe, cases):
    changed = subprocess.run(["git", "diff", "--quiet", "legacy-baseline", "--", *SOURCES], cwd=ROOT)
    if changed.returncode:
        sys.exit("Refused: the COBOL source differs from legacy-baseline.")
    GOLDEN.mkdir(exist_ok=True)
    for case in cases:
        golden_path(case).write_text(run_case(exe, case), encoding="utf-8")
    print(f"Recorded {len(cases)} golden files")


def main():
    cases = load_cases()
    exe = build(ROOT / "build" / "accountsystem.exe")
    if "--record" in sys.argv:
        record(exe, cases)
        return
    failed = failures(exe, cases)
    bad = {c["name"] for c, _, _ in failed}
    for case in cases:
        print(f"{'FAIL' if case['name'] in bad else 'PASS'}  {case['name']:<28} {case['rules']}")
    for case, expected, actual in failed:
        print("\n".join(difflib.unified_diff(expected.splitlines(), actual.splitlines(),
                                             f"golden/{case['name']}", "actual", lineterm="")))
    print(f"\n{len(cases) - len(failed)} of {len(cases)} passed")
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
