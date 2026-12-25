"""Golden-master tests: compare the program's full output with recorded output.

python tests/run_tests.py            build the current source and test it
python tests/run_tests.py --debug    the same, with COBOL runtime checks enabled
python tests/run_tests.py --record-changed   record only cases marked "changed"

Files directly in tests/golden were recorded from the legacy program and are
never rewritten. Cases with a "changed" reason use tests/golden/changed.
"""
import difflib
import sys
from concurrent.futures import ThreadPoolExecutor

from cobol import GOLDEN, ROOT, build, build_rules_test, golden_path, load_cases, run_case, run_rules_test
from system_test import build_export, run_system_tests


def failures(exe, cases):
    with ThreadPoolExecutor(4) as pool:
        outputs = list(pool.map(lambda c: run_case(exe, c), cases))
    return [(c, golden_path(c).read_text(encoding="utf-8"), out)
            for c, out in zip(cases, outputs)
            if golden_path(c).read_text(encoding="utf-8") != out]


def record_changed(exe, cases):
    for case in (c for c in cases if "changed" in c):
        path = golden_path(case)
        path.parent.mkdir(exist_ok=True)
        output = run_case(exe, case)
        if output == (GOLDEN / path.name).read_text(encoding="utf-8"):
            sys.exit(f"{case['name']} is marked changed but still matches the legacy output")
        path.write_text(output, encoding="utf-8")


def main():
    cases = load_cases()
    debug = "--debug" in sys.argv
    flags = ["-debug"] if debug else []
    suffix = "_debug.exe" if debug else ".exe"
    with ThreadPoolExecutor(3) as pool:
        bank = pool.submit(build, ROOT / "build" / "test" / f"accountsystem{suffix}", flags)
        export = pool.submit(build_export, flags, suffix)
        rules_exe = pool.submit(build_rules_test, flags, f"rules_test{suffix}")
        exe, export, rules_exe = bank.result(), export.result(), rules_exe.result()
    if "--record-changed" in sys.argv:
        record_changed(exe, cases)
    failed = failures(exe, cases)
    bad = {c["name"] for c, _, _ in failed}
    for case in cases:
        print(f"{'FAIL' if case['name'] in bad else 'PASS'}  {case['name']:<28} {case['rules']}{'  (changed)' if 'changed' in case else ''}")
    for case, expected, actual in failed:
        print("\n".join(difflib.unified_diff(expected.splitlines(), actual.splitlines(),
                                             f"golden/{case['name']}", "actual", lineterm="")))
    print(f"\n{len(cases) - len(failed)} of {len(cases)} passed: "
          f"{sum('changed' not in c for c in cases)} legacy, "
          f"{sum('changed' in c for c in cases)} changed on purpose")
    rules = run_rules_test(rules_exe)
    print("\nDirect module tests:\n" + rules.stdout + rules.stderr, end="")
    print("\nSystem tests:")
    broken = run_system_tests(exe, export)
    ok = not (failed or rules.returncode or broken)
    print("All tests passed" if ok else "TESTS FAILED")
    sys.exit(not ok)


if __name__ == "__main__":
    main()
