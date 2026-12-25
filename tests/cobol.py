"""Shared helpers: compile the COBOL system and run one test case."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ["main.cob", "console.cob", "operations.cob", "amount.cob", "account.cob", "data.cob"]
EXPORT = ["export.cob", "data.cob"]
RULES_TEST = ["tests/rules_test.cob", *SOURCES[1:]]
GOLDEN = ROOT / "tests" / "golden"
HOME = os.environ.get("COBOL_HOME", r"C:\GnuCOBOL32")
ENDLESS_LINES = 2000  # an "endless" case must still be printing after this many lines
ENDLESS_KEPT = 40     # lines of an endless case stored in the golden file


def environment(**extra):
    env = dict(os.environ)
    env.update(
        COB_MAIN_DIR=HOME + "\\",
        COB_CONFIG_DIR=HOME + r"\config",
        COB_COPY_DIR=HOME + r"\copy",
        COB_CFLAGS=f'-I"{HOME}\\include"',
        COB_LDFLAGS=f'-L"{HOME}\\lib"',
        COB_LIBRARY_PATH=HOME + r"\extras",
        PATH=HOME + r"\bin;" + env["PATH"],
    )
    env.update(extra)
    return env


def cobc(args, cwd=ROOT):
    return subprocess.run([HOME + r"\bin\cobc.exe", *args], cwd=cwd, env=environment(),
                          capture_output=True, text=True, timeout=60)


def build(output, flags=(), cwd=ROOT, sources=SOURCES):
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    result = cobc(["-x", "-I", "copybooks", *flags, *sources, "-o", str(output)], cwd)
    if result.returncode:
        raise RuntimeError(result.stderr)
    return Path(output)


def load_cases():
    return json.loads((ROOT / "tests" / "cases.json").read_text(encoding="utf-8"))


def run_case(exe, case, **extra_env):
    """Return everything the program printed, plus how it ended.

    Each case starts with a new account in its own temporary file.
    """
    with tempfile.TemporaryDirectory() as tmp:
        return _run_case(exe, case, ACCOUNT_FILE=os.path.join(tmp, "account.dat"), **extra_env)


def _run_case(exe, case, **extra_env):
    data = "".join(line + "\n" for line in case["input"])
    env = environment(**extra_env)
    if not case.get("endless"):
        try:
            r = subprocess.run([str(exe)], input=data, env=env, capture_output=True,
                               text=True, timeout=10)
        except subprocess.TimeoutExpired:
            return "[did not finish within 10 seconds]\n"
        return r.stdout + r.stderr + f"[exit code {r.returncode}]\n"
    with subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, env=env) as p:
        p.stdin.write(data)
        p.stdin.close()
        lines = []
        for line in p.stdout:
            lines.append(line)
            if len(lines) == ENDLESS_LINES:
                break
        p.kill()
        p.wait()
    if len(lines) < ENDLESS_LINES:
        return "".join(lines) + "[ended by itself]\n"
    return "".join(lines[:ENDLESS_KEPT]) + f"[still running after {ENDLESS_LINES} lines]\n"


def golden_path(case):
    """Legacy recording, or the new recording if the case was changed on purpose."""
    folder = GOLDEN / "changed" if "changed" in case else GOLDEN
    return folder / (case["name"] + ".txt")


def run_rules_test(flags=(), name="rules_test.exe", **extra_env):
    """Build and run the direct tests of the rules and storage modules."""
    exe = build(ROOT / "build" / "test" / name, flags, sources=RULES_TEST)
    with tempfile.TemporaryDirectory() as tmp:
        extra_env["ACCOUNT_FILE"] = os.path.join(tmp, "account.dat")
        return subprocess.run([str(exe)], env=environment(**extra_env), capture_output=True,
                              text=True, timeout=10)
