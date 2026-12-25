"""Phase 6's check: the whole script passes the lint, the story reviewer passed every chapter as it stands today, no
Minor finding is open in docs/polish.md, and every row of the graphics-text survey is redrawn or kept by a ruling.

The chapter files are written anew first. A verdict counts only with the review agent's own `ok` report on exactly that
text (`tools/review.py --story` makes both)."""
import re
import subprocess
import sys
from pathlib import Path

import review
from skill import SKILL

ROOT = Path(__file__).resolve().parents[1]
STORY = "work/qa/story"


def run(*args):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT).returncode


def independent():
    chapters = sorted((ROOT / STORY / "chapters").glob("*.txt"))
    open_ = [f.stem for f in chapters if not review.reviewed(f)]
    print(f"story reports: {len(chapters)} chapters, not passed as they stand: {' '.join(open_) or 'none'}")
    return bool(open_) or not chapters


def survey():
    rows = re.findall(r"^\| (G\d+) \|.*\| ([^|]*) \|$", (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8"), re.M)
    open_ = [g for g, state in rows if not state.startswith(("redrawn", "kept"))]
    print(f"graphics survey: {len(rows)} rows, open: {' '.join(open_) or 'none'}")
    return bool(open_) or not rows


if __name__ == "__main__":
    gate = Path(SKILL) / "scripts/qa_gate.py"
    failed = [run("tools/batches.py", "lint"), review.refresh(),
              run(gate, "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts", "--polish", "docs/polish.md"),
              independent(), survey()]
    sys.exit(1 if any(failed) else 0)
