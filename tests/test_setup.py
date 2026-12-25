"""The dump is the supported one."""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import check_rom


def test_rom_is_the_supported_dump():
    check_rom.check()
