"""Independent review of pairs files or story chapters by the review agent (docs/decisions.md), several at a time.

    python -X utf8 tools/review.py work/review/b015.txt ...           -> work/review/b015.md
    python -X utf8 tools/review.py --story       every chapter without a current passing verdict -> work/qa/story/reports,
                                                 its verdict, and its Minor findings into docs/polish.md

The agent only reads its prompt: brief, style reference, glossary, (story: synopsis) and the file. A file whose prompt
is unchanged since its last report is skipped. Exit 1 if a report is missing or doesn't state the file's entry count.
Story verdicts come only from here: tools/translated.py fails a chapter whose report was written for other text.
"""
import argparse
import hashlib
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parent.parent
STORY = ROOT / "work/qa/story"
GATE = Path(SKILL) / "scripts/qa_gate.py"
MARK = "the text to review =====\n"
AGENT = "codex"  # the CLI's own model and effort
RULES = """
Everything you need is in this message; don't open files or run commands. Reply with the report only, in the format of
the brief. First line: `ENTRIES N`, N from the `## END - N entries` line. Quote ids exactly. In `suggested EN` write the
complete new English of that entry, ready to paste (plain ASCII, no line breaks, no ` / `), at most the pixel room of
the old text where the box is small. Report only real problems: no praise, no restating of correct lines.
"""


def prompt(file, story):
    names = ["docs/story-reviewer-brief.md", "docs/synopsis_hub.md", "docs/synopsis.md"] if story else ["docs/reviewer-brief.md"]
    names += ["docs/style-reference.md", "docs/word-puzzles.md", "glossary.md"]
    parts = [f"===== {n} =====\n{(ROOT / n).read_text(encoding='utf-8')}" for n in names]
    return "\n\n".join([RULES, *parts, f"===== {file.name}: {MARK}{file.read_text(encoding='utf-8')}"])


def review(file, out, story):
    text = prompt(file, story)
    stamp = hashlib.sha1(text.encode()).hexdigest()
    report, key = out / f"{file.stem}.md", out / f"{file.stem}.sha1"
    sent = out / f"{file.stem}.md.prompt.md"  # reviewed() compares its text with the chapter; only antigravity saves it itself
    if report.exists() and key.exists() and key.read_text() == stamp:
        sent.write_text(text, encoding="utf-8")
        return f"{file.stem}: unchanged"
    key.unlink(missing_ok=True)
    want = re.search(r"## END - (\d+) entries", text)[1]
    why = ""
    for _ in range(2):
        try:
            p = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), AGENT, "--out", str(report)],
                               input=text, capture_output=True, text=True, encoding="utf-8", timeout=1500)
        except subprocess.TimeoutExpired:
            why = "timeout"
            continue
        got = report.read_text(encoding="utf-8") if report.exists() else ""
        if p.returncode == 0 and re.search(rf"ENTRIES\D*{want}\b", got):
            key.write_text(stamp)
            sent.write_text(text, encoding="utf-8")
            return f"{file.stem}: done, {len(re.findall(r'(?:ov[0-9]+|arm9|citr|campdata):[0-9a-f]+', got))} ids named"
        why = (p.stderr or got)[-300:].replace("\n", " ")
    return f"{file.stem}: FAILED {why}"


def run(*args):
    return subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT).returncode


def refresh():
    """Chapter files and manifest from today's script/: a chapter whose text changed loses its verdict."""
    return run("tools/batches.py", "chapters") or run(GATE, "init", STORY / "manifest.tsv", STORY / "chapters", "--glob", "*.txt")


def reviewed(chapter):
    """The chapter's report was written for exactly this text, and its verdict is the one the report gives."""
    try:
        sent = (STORY / f"reports/{chapter.stem}.md.prompt.md").read_text(encoding="utf-8").split(MARK)[-1]
        said = (STORY / f"reports/{chapter.stem}.md").read_text(encoding="utf-8").split("### Assessment")[-1]
        verdict = (STORY / f"verdicts/{chapter.stem}.tsv").read_text(encoding="utf-8").split("\t")[1]
    except (OSError, IndexError):
        return False
    lines = [[ln for ln in t.splitlines() if ln.strip()] for t in (sent, chapter.read_text(encoding="utf-8"))]
    return lines[0] == lines[1] and verdict == "ok" and said.strip(" \n`*").lower().startswith("ok")


def story(jobs):
    if refresh():
        return 1
    files = [f for f in (STORY / "chapters").glob("*.txt") if not reviewed(f)]
    files.sort(key=lambda f: -f.stat().st_size)  # the longest reviews first, so none is left running alone at the end
    out = STORY / "reports"
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(jobs) as pool:
        failed = 0
        for f, line in zip(files, pool.map(lambda f: review(f, out, True), files)):
            print(line, flush=True)
            failed |= "FAILED" in line or run(GATE, "verdict", out / f"{f.stem}.md", STORY / f"verdicts/{f.stem}.tsv",
                                              "--polish", "docs/polish.md")
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--story", action="store_true")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    if a.story == bool(a.files):
        ap.error("give pairs files, or --story alone")
    if a.story:
        return story(a.jobs)
    with ThreadPoolExecutor(a.jobs) as pool:
        lines = list(pool.map(lambda f: review(f, f.parent, False), a.files))
    print("\n".join(lines))
    return any("FAILED" in ln for ln in lines)


if __name__ == "__main__":
    sys.exit(main())
