"""Concealment must not erase the actual directional gait."""
from pathlib import Path
import re
from PIL import Image
import numpy as np

DIR = Path(__file__).resolve().parents[2] / 'games/tbs/src/graphics/sprite'


def test_concealed_mystery_walk():
    with Image.open(DIR / 'spr_490.png') as im:
        assert im.mode == 'P' and im.size == (32, 33 * 32)
        assert tuple(im.getpalette()[3:6]) == (0, 0, 0)
        frames = np.asarray(im).reshape(33, 32, 32)
        assert set(np.unique(frames)) == {0, 1}
        with Image.open(DIR / 'spr_560.png') as seen:  # her own figure, in black
            assert np.array_equal(frames, (np.asarray(seen) != 0).reshape(33,32,32))
    scripts = (DIR / 'spr_490.tsv').read_text().splitlines()
    assert len(scripts) == 11
    for script in scripts:
        assert all(int(base)+2 < len(frames) for base in re.findall(r'frame (\d+)', script))
    for i in (2, 5):
        assert scripts[i].endswith('loop')
        bases = [int(n) for n in re.findall(r'frame (\d+)', scripts[i])]
        for facing in range(3):
            assert len({frames[b+facing].tobytes() for b in bases}) >= 4
