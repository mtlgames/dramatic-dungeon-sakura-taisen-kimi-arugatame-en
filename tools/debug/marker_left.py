"""Japanese still drawn by a marker build, from its DRAW logs: strings the extractor missed (or data, e.g. a player name).

    python -X utf8 tools/debug/marker_left.py LOGDIR...     exit 1 if any
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import boxlog  # noqa: E402

JP = re.compile(r"[ぁ-ヶ一-龠々]")

left = defaultdict(list)
for d in boxlog.draws(sys.argv[1:]):
    if JP.search(d["text"]):
        left[d["text"]].append(d)
for text, ds in left.items():
    print(len(ds), f"{ds[0]['caller']} {ds[0]['w']}x{ds[0]['h']} x{ds[0]['x']}", ds[0]["at"], text, sep="\t")
sys.exit(bool(left))
