"""R581: only the leap pair and its script may change."""
from pathlib import Path
import hashlib
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/dark_story'))
from refine_ash_jenna_leap import candidate, BODY, SWORD, DEST


def test_leap_scope_and_native_palette():
    with Image.open(DEST) as sheet:
        assert sheet.mode == 'P' and sheet.size == (64, 1024)
        assert hashlib.sha256(sheet.crop((0, 0, 64, 896)).tobytes()).hexdigest() == 'e45abf0cf3ec375edcc322600cdfaf667969537242df5dc3b72b9f58343ecd3c'
        assert hashlib.sha256(bytes(sheet.getpalette())).hexdigest() == '56365008e21ae788a5c9462fd31eb21c9841e96e756b3d94e8113155853de169'
        native = Image.open(BODY)
        weapon = Image.open(SWORD)
        assert candidate(sheet, native, weapon).tobytes() == sheet.tobytes()
        pixels = np.array(sheet)
        for dst, src in ((14, 6), (15, 7)):
            pose = pixels[dst*64:(dst+1)*64]
            source = np.array(native)[src*64:(src+1)*64]
            blade = np.array(weapon)[src*64:(src+1)*64] != 0
            assert np.array_equal(pose != 0, source != 0)
            assert np.array_equal(pose[blade], source[blade])
        assert pixels[14*64+16,31] == 44
        assert not np.array_equal(pixels[14*64:15*64], pixels[15*64:16*64])


def test_leap_retains_grounded_strike_and_anticipation():
    rows = (ROOT / 'games/tbs/src/graphics/sprite/spr_477.tsv').read_text().splitlines()
    assert rows[2] == 'anim\tframe 14 15, frame 4 6, hold'
    assert rows[7] == 'anim\tframe 2 4, hold'
    assert rows[6] == 'anim\tframe 2 3, frame 14 9, frame 2 3, frame 14 3, play 1'
