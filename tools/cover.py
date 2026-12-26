"""Text coverage: which strings of the English build the tours drew (DRAW lines of tools/debug/drawlog.lua).

    python -X utf8 tools/cover.py [--list GROUP] [--runs-for ID,ID]
Reads every work/qa/tour/**/log.txt, writes build/strings.tsv (id, number), build/text.tsv (id, group, jp, en) and
work/qa/cover/<run>/log.txt (TEXT <number>), then prints strings shown per group. Exit 1 while a string is neither
shown nor in docs/text_unshown.tsv (id or group:<name>, reason). skill's textcover.py reads the same files.
A string counts as shown when it was drawn with exactly its English (a %s / %d stands for anything): the same words in
two places count for both, and each group's own window is proven by docs/boxes.tsv.
"""
import argparse
import re
import sys
from collections import Counter, defaultdict

import boxgate
import insert
import markers
from check_rom import ROOT

DRAW = re.compile(r"^DRAW \S+ \d \S+ \S+ frame \d+ (\w+)", re.M)
CODES = re.compile(rb"\x01[\x01-\x0f]|\x13[ 0-9,]*;|\x0d")
PRINTF = re.compile(rb"%[-+ 0#]*\d*(?:\.\d+)?[cdsuxX]")
TOUR, COVER = ROOT / "work/qa/tour", ROOT / "work/qa/cover"


def lines(raw):
    """The drawn lines of a string, without colour codes and the blanks around them."""
    return [x for x in (ln.strip(b"\x7f ") for ln in CODES.sub(b"", raw).split(b"\n")) if x]


def strings():
    """id -> its lines as bytes, for every text entry with English in it."""
    out = {}
    for i, e in boxgate.entries().items():
        if e["en"] and not markers.is_data(i):
            if got := lines(insert.to_game(e["en"])):
                out[i] = got
    return out


def matcher(table):
    """drawn line (bytes) -> ids of the strings that have it."""
    plain, forms = defaultdict(set), defaultdict(set)
    for i, ls in table.items():
        for n, ln in enumerate(ls):
            (forms if PRINTF.search(ln) else plain)[ln].add((i, n))
    forms = {re.compile(rb"\s*" + rb".*?".join(map(re.escape, PRINTF.split(f))) + rb"\s*", re.S): v for f, v in forms.items()
             if PRINTF.sub(b"", f).strip(b"\x7f :/()+-.%")}  # "%s %s" alone says nothing
    return plain, forms


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", help="print the strings of this group that were never shown")
    ap.add_argument("--runs-for")
    a = ap.parse_args()
    table, entries = strings(), boxgate.entries()
    num = {i: n + 1 for n, i in enumerate(table)}
    of = {i: boxgate.group(i) for i in table}
    (ROOT / "build/strings.tsv").write_text("".join(f"{i}\t{n:x}\n" for i, n in num.items()), encoding="utf-8")
    (ROOT / "build/text.tsv").write_text("id\tgroup\tjp\ten\n" + "".join(
        f"{i}\t{of[i]}\t{entries[i]['jp']}\t{entries[i]['en']}\n" for i in table), encoding="utf-8")
    plain, forms = matcher(table)
    memo, shown, runs = {}, set(), {}
    for log in sorted(TOUR.glob("**/log.txt")):
        got = set()
        for h in set(DRAW.findall(log.read_text(encoding="utf-8", errors="replace"))):
            if h not in memo:
                hit = set()
                for ln in lines(bytes.fromhex(h)):
                    hit |= plain.get(ln) or {x for f, v in forms.items() if f.fullmatch(ln) for x in v}
                memo[h] = hit
            got |= memo[h]
        run = log.parent.relative_to(TOUR).as_posix()
        whole = Counter(i for i, _ in got)
        runs[run] = {i for i, n in whole.items() if n == len(table[i])}  # every line of it
        shown |= runs[run]
        out = COVER / run / "log.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("".join(f"TEXT {num[i]:x}\n" for i in sorted(runs[run], key=num.get)), encoding="utf-8")
    if a.runs_for:
        want = set(a.runs_for.split(","))
        print(*[r for r, ids in runs.items() if ids & want], sep="\n")
        return 0
    waive = ROOT / "docs/text_unshown.tsv"
    waived = dict(ln.split("\t", 1) for ln in waive.read_text(encoding="utf-8").splitlines() if "\t" in ln
                  and ln[0] != "#") if waive.exists() else {}
    left = [i for i in table if i not in shown and i not in waived and f"group:{of[i]}" not in waived]
    total, miss = Counter(of.values()), Counter(of[i] for i in left)
    for g, n in sorted(total.items()):
        print(f"{g}\t{n - miss[g]}/{n}")
    if a.list:
        for i in left:
            if of[i] == a.list:
                print(i, entries[i]["en"], sep="\t")
    print(f"{len(table) - len(left)}/{len(table)} strings shown or waived, {len(left)} left")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
