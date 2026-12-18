#!/usr/bin/env python3
"""Build the prologue's Wise One battle sheet from the game's own field sprite (SPR_252).

Nothing is drawn: each 32x32 field frame is enlarged with the Scale2x rule and
sampled to 48x48, in the original palette indexes, and stands in the top of a
64x64 cell so that he floats over the battle's ground shadow. Each pose is a
five-frame group in the original field order: front diagonal, side, rear
diagonal, front, rear. The native kind-5 facing table selects the view.

    python3 tools/dark_story/build_wise_one_battle.py [--check]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parents[2] / 'games/tbs/src/graphics'
SOURCE, DEST = ART / 'sprite/spr_252.png', ART / 'monster/wise_one.png'
SIZE, CELL = 48, 64
# Native kind-5 field order; preserve the perspective in every eye state.
# (source frames, rows from the top of the cell)
POSES = [(range(0, 5), 2), (range(0, 5), 1), (range(0, 5), 0),
         (range(5, 10), 1), (range(10, 15), 1),
         ((0, 1, 2, 16, 4), 1)]  # looking down: native straight-down eye only



def scale2x(a):
    p = np.pad(a, 1, 'edge')
    up, right, left, down = p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2], p[2:, 1:-1]
    o = np.repeat(np.repeat(a, 2, 0), 2, 1)
    o[::2, ::2] = np.where((left == up) & (left != down) & (up != right), up, a)
    o[::2, 1::2] = np.where((up == right) & (up != left) & (right != down), right, a)
    o[1::2, ::2] = np.where((down == left) & (down != right) & (left != up), left, a)
    o[1::2, 1::2] = np.where((right == down) & (right != up) & (down != left), down, a)
    return o


def build():
    source = Image.open(SOURCE)
    art = np.array(source)
    pick = (np.arange(SIZE) * 128 + 64) // SIZE
    cells = []
    for frames, top in POSES:
        for frame in frames:
            big = scale2x(scale2x(art[frame * 32:frame * 32 + 32]))[np.ix_(pick, pick)]
            cell = np.zeros((CELL, CELL), 'uint8')
            cell[top:top + SIZE, (CELL - SIZE) // 2:(CELL + SIZE) // 2] = big
            cells.append(cell)
    sheet = Image.fromarray(np.concatenate(cells))
    sheet.putpalette(source.getpalette())
    return sheet


if __name__ == '__main__':
    sheet = build()
    if '--check' in sys.argv:
        old = Image.open(DEST)
        sys.exit(0 if old.size == sheet.size and old.tobytes() == sheet.tobytes() else 'wise_one.png is stale')
    sheet.save(DEST)
