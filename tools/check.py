"""check.py: the repo's one-command check (the pre-commit hook runs it). Exit 1 when anything fails.

The test files run side by side; each one's output is printed when it is done.
--fit (phase 7's check) adds the width gate and tools/translated.py (final text, polish list ticked); both need the
proof shots and story reports of work/, which aren't in git."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(args):
    # stdin=DEVNULL: a harness may run us with an invalid stdin handle, which Popen can't duplicate (WinError 6)
    r = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL,stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(f"{Path(args[-1]).name}\n{r.stdout}", end="", flush=True)
    return r.returncode


if __name__ == "__main__":
    files = sorted((ROOT / "tests").glob("test_*.py"))
    with ThreadPoolExecutor(4) as ex:
        codes = list(ex.map(run, [["tools/batches.py", "lint"]] + [["-m", "pytest", "-q", str(f)] for f in files]))
    if "--fit" in sys.argv:
        codes += [run(["tools/boxgate.py"]), run(["tools/translated.py"])]
    sys.exit(1 if any(codes) or not files else 0)
