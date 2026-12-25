"""Phase 6's check: the whole script passes the lint, every chapter has a current story-pass verdict, and every row of
the graphics-text survey is redrawn or kept by a ruling. Exit 0 only when all three hold.

The chapter files are written anew first, so English edited after a chapter's verdict makes that verdict stale."""
import re
import subprocess
import sys
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
STORY = "work/qa/story"


def run(*args):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT).returncode


def survey():
    rows = re.findall(r"^\| (G\d+) \|.*\| ([^|]*) \|$", (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8"), re.M)
    open_ = [g for g, state in rows if not state.startswith(("redrawn", "kept"))]
    print(f"graphics survey: {len(rows)} rows, open: {' '.join(open_) or 'none'}")
    return bool(open_) or not rows


if __name__ == "__main__":
    gate = Path(SKILL) / "scripts/qa_gate.py"
    failed = [run("tools/batches.py", "lint"), run("tools/batches.py", "chapters"),
              run(gate, "init", f"{STORY}/manifest.tsv", f"{STORY}/chapters", "--glob", "*.txt"),
              run(gate, "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts"), survey()]
    sys.exit(1 if any(failed) else 0)
