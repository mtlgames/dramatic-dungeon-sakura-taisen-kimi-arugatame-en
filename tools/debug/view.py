"""English lines -> a VIEW value for warp.lua's string viewer: python -X utf8 tools/debug/view.py "Line one" "Line two" """
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from insert import to_game  # noqa: E402

print("VIEW='" + ",".join("hex:" + to_game(t).hex() for t in sys.argv[1:]) + "'")
