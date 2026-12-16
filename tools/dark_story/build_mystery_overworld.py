#!/usr/bin/env python3
"""Build the concealed High Empyror field sprite from Menardi's native poses.

Preserve the three-way facing groups and native walk cycle; every visible
pixel is opaque black. Never change portrait or battle graphics. The previous
three-frame asset held frame zero in every animation and slid when moved.
"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / 'games/tbs/src/graphics/sprite'
BASE = DIR / 'spr_033.png'
DEST = DIR / 'spr_490.png'
ANIMS = DIR / 'spr_490.tsv'
FRAME = 32
FRAMES = 33  # eleven complete three-direction pose groups; exclude special defeat art


def build():
    with Image.open(BASE) as base:
        assert base.mode == 'P' and base.width == FRAME and base.height >= FRAME * FRAMES
        raw = base.getpalette()
        assert tuple(raw[3:6]) == (0, 0, 0), 'opaque black palette entry changed'
        out = (np.asarray(base)[:FRAME * FRAMES] != 0).astype(np.uint8)
    assert set(np.unique(out)) == {0, 1}
    sheet = Image.fromarray(out, 'P')
    sheet.putpalette(raw)
    sheet.save(DEST, optimize=False)
    # Native Menardi idle, walk, step and gesture scripts all reference full
    # facing groups 0..32. Keep the existing six-slot interface; slot 5 uses
    # the same gait at a faster cadence for callers selecting run.
    lines = (DIR / 'spr_033.tsv').read_text().splitlines()[:5]
    lines.append('anim\tframe 30 6, frame 15 6, frame 18 6, frame 21 6, frame 24 6, frame 27 6, loop')
    ANIMS.write_text('\n'.join(lines) + '\n')
    print(f'Rebuilt {DEST.relative_to(ROOT)}: {FRAMES} frames, six animations')


if __name__ == '__main__':
    build()
