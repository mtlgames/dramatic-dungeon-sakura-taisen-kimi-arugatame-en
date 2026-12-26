"""Review reports -> one fix file: `id<TAB>suggested EN` for every finding with a paste-ready last code span.

    python -X utf8 tools/findings.py work/review/b015.md ... --out work/review/fix_b015.tsv [--minor]

Prints the findings it can't turn into a row (no suggestion, or an id it doesn't know) for a hand decision. Read the
file before `tools/batches.py fix`: a reviewer can be wrong.
"""
import argparse
import re
import sys
from pathlib import Path

import batches

ID = r"(?:ov\d\d|arm9|citr|campdata):[0-9a-f]+"


def findings(text):
    """(severity, id, line) of each bullet of a report."""
    level = None
    for ln in text.splitlines():
        if m := re.match(r"#+\s*(?:Issues\s*[-:]\s*)?(Critical|Important|Minor)", ln, re.I):
            level = m[1].lower()
        elif re.match(r"#+\s*Assessment", ln, re.I):
            level = None
        elif level and re.match(rf"\s*(?:[-*\d.]+\s|`?{ID})", ln):  # codex writes no bullet
            if ids := re.findall(ID, ln.split(" - ")[0]) or re.findall(ID, ln)[:1]:
                yield level, ids, ln.strip()


def suggestion(line):
    """The last code span, or what follows the last " - "; None if it holds an id or Japanese."""
    spans = [s for s in re.findall(r"`([^`]+)`", line) if not re.fullmatch(ID, s)]
    if spans and line.rstrip(" .").endswith("`"):
        s = spans[-1].strip()
    elif line.count(" - ") >= 3:
        s = line.rsplit(" - ", 1)[1].strip()
    else:
        return None
    return None if re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", s) or re.search(r"\w/\w|\.tsv|\.md", s) else s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reports", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--minor", action="store_true", help="Minor findings too")
    a = ap.parse_args()
    known = batches.index()
    rows, hand = {}, []
    for f in a.reports:
        for level, ids, line in findings(f.read_text(encoding="utf-8")):
            if level == "minor" and not a.minor:
                continue
            en = suggestion(line)
            if en and len(ids) == 1 and ids[0] in known:
                rows[ids[0]] = en
            else:
                hand.append(f"{f.stem} {level}: {line}")
    a.out.write_text("".join(f"{i}\t{en}\n" for i, en in rows.items()), encoding="utf-8", newline="\n")
    print(f"{len(rows)} fixes in {a.out}")
    print("\n".join(hand))


if __name__ == "__main__":
    sys.exit(main())
