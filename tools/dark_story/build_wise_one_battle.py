#!/usr/bin/env python3
"""Build the prologue's Wise One battle sheet from the game's own field sprite (SPR_252).

Nothing is drawn: each 32x32 field frame is enlarged with the Scale2x rule and
sampled to 48x48, in the original palette indexes, and stands in the top of a
64x64 cell so that he floats over the battle's ground shadow. Each pose is a
pair, seen from the front (turned toward the party) and from his side, as the battle camera turns.

    python3 tools/dark_story/build_wise_one_battle.py [--check]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ART = Path(__file__).resolve().parents[2] / 'games/tbs/src/graphics'
SOURCE, DEST = ART / 'sprite/spr_252.png', ART / 'monster/wise_one.png'
SIZE, CELL = 48, 64
#        (front, back, rows from the top of the cell)
POSES = [(0, 1, 2), (0, 1, 1), (0, 1, 0),    # 0, 2, 4: watching, with a slow float
         (5, 6, 1), (10, 11, 1),             # 6, 8: eye half closed, closed
         (3, 1, 1), (8, 6, 1), (13, 11, 1),  # 10, 12, 14: looking straight at her: open, half, closed
         (16, 1, 1)]                         # 16: looking down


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
    for front, back, top in POSES:
        for frame in (front, back):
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
