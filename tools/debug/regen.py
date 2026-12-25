"""Regenerate every debug-tool scene from a cold boot (phase 2 check): states + proof shots in work/states/.

Runs on the build if there is one, else the dump. Extra args go to scene_states.py (e.g. --resume, --jobs 2).
"""
import subprocess
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from check_rom import ROOT  # noqa: E402
from skill import SCRIPTS  # noqa: E402

built = ROOT / "build" / "sakura-kimi-arugatame_en.nds"
rom = built if built.is_file() else ROOT / "rom" / "Dramatic Dungeon Sakura Taisen - Kimi Arugatame.nds"
sys.exit(subprocess.run([sys.executable, "-X", "utf8", f"{SCRIPTS}/scene_states.py", "regen", "tools/debug/scenes.tsv",
                         "--rom", str(rom), "--warp", "tools/debug/warp.lua", "--out", "work/states", "--jobs", "4",
                         *sys.argv[1:]], cwd=ROOT).returncode)
