"""Every string has a box (docs/boxes.tsv), and the width rule counts pixels as the engine draws them."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import boxgate  # noqa: E402
import markers  # noqa: E402


def test_every_string_has_a_box():
    boxes = boxgate.boxes()
    assert not [i for i in boxgate.entries() if not markers.is_data(i) and boxgate.group(i) not in boxes]


def test_groups():
    # story choices are found through the calls that set them, not by their look
    for id_, g in (("ov14:005f04", "choice"), ("ov15:004bd4", "dialogue"), ("arm9:1a71e5", "verb"), ("arm9:1883b8", "w72"),
                   ("arm9:18ad24", "voice"), ("campdata:00003", "help_chapter")):
        assert boxgate.group(id_) == g, id_


def test_width():
    w = boxgate.widths()
    assert boxgate.width("[c:08]10%[c:02] ", w) == w["1"] + w["0"] + w["%"] + 4  # codes 0 px, our space 4 px
    assert boxgate.width("%3d%s", w) == 18
    assert boxgate.width("大", w) == 12
