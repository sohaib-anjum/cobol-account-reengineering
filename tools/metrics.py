"""Source metrics for before/after comparison. Needs: pip install lizard

python tools/metrics.py [output.json]
"""
import json
import re
import sys
from pathlib import Path

import lizard

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from cobol import EXPORT, SOURCES, cobc  # noqa: E402

OPEN = {"IF", "EVALUATE"}


def max_nesting(code):
    """Deepest IF / EVALUATE / inline PERFORM nesting; a period closes all of them."""
    code = re.sub(r"\"[^\"]*\"|'[^']*'", "x", code)
    depth = deepest = 0
    for token in re.findall(r"PERFORM\s+(?:UNTIL|VARYING|WITH)|[\w-]+|\.(?=\s|$)", code):
        if token == ".":
            depth = 0
        elif token in OPEN or token.startswith("PERFORM "):
            depth += 1
        elif token in ("END-IF", "END-EVALUATE", "END-PERFORM"):
            depth -= 1
        deepest = max(deepest, depth)
    return deepest


def measure(source):
    path = ROOT / source
    text = path.read_text()
    code = text.split("PROCEDURE DIVISION", 1)[1]
    result = lizard.analyze_file(str(path))
    complexity = [f.cyclomatic_complexity for f in result.function_list]
    warnings = cobc(["-fsyntax-only", "-I", "copybooks", "-Wall", "-Wextra", source]).stderr
    return {
        "lines": len(text.splitlines()),
        "code_lines": result.nloc,
        "routines": len(complexity),
        "max_complexity": max(complexity),
        "total_complexity": sum(complexity),
        "max_nesting": max_nesting(code),
        "call_sites": len(re.findall(r"\bCALL\s+'", code)),
        "programs_called": len(set(re.findall(r"\bCALL\s+'([\w-]+)'", code))),
        "console_statements": len(re.findall(r"\b(?:DISPLAY|ACCEPT)\s", code)),
        "warnings": warnings.count("warning:"),
        "unterminated_ifs": warnings.count("warning: IF statement"),
    }


def main():
    data = {s: measure(s) for s in [*SOURCES, EXPORT[0]]}
    keys = list(next(iter(data.values())))
    print("| Metric | " + " | ".join(data) + " |\n|---|" + "---|" * len(data))
    for key in keys:
        print(f"| {key} | " + " | ".join(str(data[s][key]) for s in data) + " |")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
