"""Statement and decision coverage, measured with GnuCOBOL's runtime trace.

Decisions are the outcomes of IF (true, false) and EVALUATE (one per WHEN).
"""
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from cobol import ROOT, SOURCES, build, golden_path, load_cases, run_case, run_rules_test

VERBS = "MOVE|IF|DISPLAY|ACCEPT|CALL|ADD|SUBTRACT|PERFORM|EVALUATE|GOBACK|STOP|COMPUTE|EXIT|SET|CONTINUE"
TRACE = re.compile(r"Program-Id:\s+(\S+)\s+([A-Z][A-Z ]*?)\s+Line:\s+(\d+)")


def statements(path):
    """Return the program name, {line: verb} and the number of WHEN branches."""
    text = path.read_text()
    name = re.search(r"PROGRAM-ID\.\s+([\w-]+)", text).group(1)
    found, whens, active = {}, 0, False
    for number, line in enumerate(text.splitlines(), 1):
        body = line[7:72].strip()
        if body.startswith("PROCEDURE DIVISION"):
            active = True
            continue
        if not active or line[6:7] == "*" or body.startswith("*>"):
            continue
        whens += body.startswith("WHEN ")
        match = re.match(rf"(?:ELSE\s+)?({VERBS})\b", body)
        if match:
            found[number] = match.group(1)
    return name, found, whens


def main():
    exe = build(ROOT / "build" / "test" / "trace.exe", ["-ftraceall"])
    cases = load_cases()
    with tempfile.TemporaryDirectory() as tmp:
        def trace(case):
            log = Path(tmp) / (case["name"] + ".trc")
            out = run_case(exe, case, COB_SET_TRACE="Y", COB_TRACE_FILE=str(log))
            same = out == golden_path(case).read_text(encoding="utf-8")
            return same, log.read_text(errors="replace")
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(trace, cases))
        log = Path(tmp) / "rules_test.trc"
        rules = run_rules_test(["-ftraceall"], "rules_trace.exe",
                               COB_SET_TRACE="Y", COB_TRACE_FILE=str(log))
        rules_log = log.read_text(errors="replace")
    print(f"Traced build matches golden output: {sum(s for s, _ in results)} of {len(cases)}")
    print(f"Direct rules tests: {'passed' if rules.returncode == 0 else 'FAILED'}")
    print("\nMenu tests only")
    report([log for _, log in results])
    print("\nMenu tests and direct rules tests")
    report([log for _, log in results] + [rules_log])


def report(logs):

    hit, branches = set(), set()
    for log in logs:
        previous = {}
        for program, verb, line in TRACE.findall(log):
            if verb in ("WHEN", "UNTIL"):  # condition tests, not executed statements
                continue
            line = int(line)
            hit.add((program, line))
            if program in previous:
                branches.add((program, previous[program], line))
            previous[program] = line

    totals = [0, 0, 0, 0]
    for source in SOURCES:
        name, stmts, whens = statements(ROOT / source)
        lines = sorted(stmts)
        missed = [n for n in lines if (name, n) not in hit]
        decided = decisions = 0
        untaken = []
        for index, number in enumerate(lines):
            if stmts[number] not in ("IF", "EVALUATE"):
                continue
            following = {b for p, a, b in branches if p == name and a == number}
            if stmts[number] == "EVALUATE":
                decisions += whens
                decided += len(following)
                continue
            true_line = lines[index + 1]
            taken = {"true": true_line in following, "false": bool(following - {true_line})}
            decisions += 2
            decided += sum(taken.values())
            untaken += [f"line {number} {k}" for k, v in taken.items() if not v]
        print(f"{source:<15} statements {len(lines) - len(missed)}/{len(lines)}  "
              f"decisions {decided}/{decisions}"
              + (f"  not executed: lines {missed}; not taken: {untaken}" if missed or untaken else ""))
        for i, v in enumerate((len(lines) - len(missed), len(lines), decided, decisions)):
            totals[i] += v
    s, sn, d, dn = totals
    print(f"{'Total':<15} statements {s}/{sn} ({s / sn:.1%})  decisions {d}/{dn} ({d / dn:.1%})")


if __name__ == "__main__":
    main()
