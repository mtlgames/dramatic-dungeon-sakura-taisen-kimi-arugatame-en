"""Write script/<source>.json from the dump. Re-running keeps the English already there (matched by id and jp)."""
import json
import sys

from textfmt import ROOT, entries, load_rom

SCRIPT = ROOT / "script"


def main():
    SCRIPT.mkdir(exist_ok=True)
    total = 0
    for name, data in load_rom().items():
        path = SCRIPT / f"{name}.json"
        old = {e["id"]: e for e in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
        out = entries(name, data)
        for e in out:
            prev = old.pop(e["id"], None)
            del e["off"]  # the id holds it (tables: the build reads the offsets from the file)
            same = prev and prev["jp"] == e["jp"]
            e["en"] = prev["en"] if same else ""
            if same and "text" in prev:  # the English of the whole box (units.py)
                e["text"] = prev["text"]
        lost = [i for i, e in old.items() if e.get("en")]
        if lost:
            sys.exit(f"{path.name}: {len(lost)} translated entries would be dropped: {lost[:5]}")
        path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        total += len(out)
        print(f"{name}: {len(out)}")
    print(total, "entries")


if __name__ == "__main__":
    sys.exit(main())
