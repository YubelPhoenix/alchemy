"""R567 Heart's native-size directional attack cells; no motion overrides."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/dark_story'))
from rear_battle_frames import packed_size


def test_heart_attack_pairs_share_idle_scale_and_ground():
    sheet = Image.open(ROOT / 'games/tbs/src/graphics/monster/purple_beast.png')
    pixels = np.asarray(sheet).reshape(12, 64, 64)
    assert sheet.mode == 'P' and pixels.max() <= 223
    assert packed_size(np.asarray(sheet)) <= 16384
    for slot, idle, name in ((2, 0, 'heart_approach_front'), (3, 1, 'heart_approach_rear'),
                             (4, 0, 'heart_strike_front'), (5, 1, 'heart_strike_rear')):
        art = Image.open(ROOT / f'assets/rear_battle/{name}.png')
        assert art.getpalette()[:672] == sheet.getpalette()[:672]
        assert np.array_equal(pixels[slot], np.asarray(art))
        y, x = np.where(pixels[slot])
        iy, _ = np.where(pixels[idle])
        assert y.min() == iy.min() and y.max() == iy.max() == 63
        assert np.array_equal(pixels[slot, 54:], pixels[idle, 54:])
        assert x.max() - x.min() + 1 <= 43
    assert not np.array_equal(pixels[2], pixels[3])
    assert not np.array_equal(pixels[4], pixels[5])


def test_heart_attack_camera_pair_selection():
    source = (ROOT / 'games/tbs/src/field/field/ashfall_rear_facing.h').read_text()
    heart = source.split('case 484: /* Heart */', 1)[1].split('case 491:', 1)[0]
    assert 'frame == 0 || frame == 2 || frame == 4 || frame == 10' in heart
    assert 'nativeFacing : fallback' in heart
    assert (ROOT / 'games/tbs/src/graphics/sprite/spr_484.tsv').read_text().splitlines()[2] == 'anim\tframe 2 15, frame 4 6, hold'
