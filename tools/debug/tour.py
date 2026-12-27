"""Warp to scenes of a build in parallel from a cold boot, mash A, log every drawn string with its window (drawlog.lua).

    python -X utf8 tools/debug/tour.py ROM OUTDIR [--frames 6000] [--jobs 6] [scene ...]     (default: every scene)
Each scene gets OUTDIR/<scene>/ with shots, log.txt; exit 1 when a scene's emulator run fails.
"""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from skill import SCRIPTS  # noqa: E402


# full bags for the item list (stress.lua): the ten longest names, then item numbers from-to
BAGS = {"bag1": [189, 187, 131, 181, 188, 186, 185, 136, 221, 39],
        **{f"bag{n}": range(a, a + 20) for n, a in enumerate((1, 60, 100, 160, 255, 283), 2)}}
STEPS = {"step7": (12000, 60), "step95": (30000, 90), "step96": (30000, 90)}  # (frames, frames per shot): credits, after


def scenes():
    lines = (ROOT / "tools/debug/scenes.tsv").read_text(encoding="utf-8").splitlines()
    return [ln.split("\t")[0] for ln in lines if ln.strip() and not ln.startswith("#")] + [*BAGS, *STEPS]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("out")
    ap.add_argument("--frames", type=int, default=6000)
    ap.add_argument("--shot-every", type=int, default=60)
    ap.add_argument("--jobs", type=int, default=6)  # emu.py also caps emulators machine-wide
    ap.add_argument("scene", nargs="*")
    a = ap.parse_intermixed_args()

    def run(s):
        out = Path(a.out) / s
        frames, every = (6600, 60) if s in BAGS else STEPS.get(s, (a.frames, a.shot_every))
        cmd = [sys.executable, "-X", "utf8", f"{SCRIPTS}/emu.py", a.rom, "--out", str(out), "--script",
               "tools/debug/warp.lua", "--script", "tools/debug/drawlog.lua", "--var",
               f"SCENE='{'m_item' if s in BAGS else s}'", "--frames", str(frames), "--shot-every", str(every),
               "--timeout", "2400"]  # slow when the machine is shared
        if s.startswith("s"):  # story scenes and shops: page through the text
            cmd += ["--mash", "30"]
        if s in STEPS:
            cmd += ["--debugger"]
        if s in BAGS:
            cmd += ["--debugger", "--script", "tools/debug/stress.lua", "--var", f"ITEMS='{','.join(map(str, BAGS[s]))}'"]
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")
        if r.returncode:
            print(s, "exit", r.returncode, (r.stdout + r.stderr)[-300:], flush=True)
        return r.returncode

    with ThreadPoolExecutor(a.jobs) as ex:
        codes = list(ex.map(run, a.scene or scenes()))
    print(f"{len(codes)} scenes, {sum(map(bool, codes))} failed")
    return 1 if any(codes) else 0


if __name__ == "__main__":
    sys.exit(main())
