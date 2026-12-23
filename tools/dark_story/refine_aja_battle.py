#!/usr/bin/env python3
"""Aja's battle sheet: her original art, on the poses and pivots of the repaired fight.

The author rejected the R565 redrawn face and colours on 18 December 2026 and
asked for the old sprite back with the fight fixes kept. Every front pose is the
pixels of assets/aja/battle_source.png. Her standing backs, which that sheet
never had, are the same stance mirrored, with the head and tied hair of her own
spin (cell 30), the one old pose that shows her from behind.

    python3 tools/dark_story/refine_aja_battle.py [--check]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'games/tbs/src/graphics'
SOURCE, DEST = ROOT / 'assets/aja/battle_source.png', ART / 'monster/aja.png'
CELL = 64
source = Image.open(SOURCE)
INK = 217


def cell(k):
    return np.array(source)[k * CELL:k * CELL + CELL]


HAIR_ROWS, HAIR_LEFT, HAIR_RIGHT = 23, 34, 56
IDLE = [0, 12, 16, 18, 22, 26]
TURNED = [k + 1 for k in IDLE + [6, 8]] + [2, 3, 4, 5, 28, 29, 30, 31, 32, 33, 34, 35]
SPARE = [10, 14, 20, 24]         # left out of the loop so that fronts and backs fit her two 16 KB slots


def head_column(a):
    """The middle of her head: the topmost rows of the pose."""
    rows = np.where((a > 0).any(1))[0]
    return int(round(np.where(a[rows[0]:rows[0] + 6] > 0)[1].mean())), int(rows[0])


def rear(k):
    """The same stance from behind: the mirrored body under the hair of her spin."""
    o = cell(k)[:, ::-1].copy()
    x, y = head_column(o)
    spin = cell(30)
    sx, sy = head_column(spin)
    hair = spin[sy:sy + HAIR_ROWS].copy()
    hair[:, :HAIR_LEFT] = 0                      # not her arms
    hair[:, HAIR_RIGHT:] = 0
    o[y:y + 10, max(0, x - 7):x + 8] = 0         # her face, and any loose lock beside it
    o[y:y + 8, max(0, x - 13):x + 14] = 0
    ys, xs = np.where(hair > 0)
    for v, u in zip(ys, xs):
        nx, ny = u + x - sx, v + y
        if 0 <= nx < CELL and 0 <= ny < CELL:
            o[ny, nx] = hair[v, u]
    return o


def grounded_slash(front_slash, idle):
    """Keep the authored upper-body slash, with the standing boot baseline.

    Reuse the matching native-colour leg pixels rather than moving the whole
    airborne pose downward. Lower the blade tip for a body-level slash.
    """
    o = front_slash.copy()
    # The sword hand is at x32; lower the extended blade progressively.
    for x in range(32):
        column = o[:, x].copy()
        o[:, x] = 0
        shift = (31 - x) * 9 // 31
        o[shift:, x] = column[:CELL - shift]
    # The standing hips and slash hips overlap at x40..50; preserve the
    # slash torso, then transplant the standing lower leg at its own scale.
    o[44:, 32:] = 0
    legs = idle[44:, 32:53]
    o[44:, 39:60] = legs
    return o


def bake_attack_pivot(pose, dx, dy, blade_side):
    """Store the ground pivot in the pixels, not in frame-dependent OAM.

    On GBA, newly uploaded OBJ pixels can appear before the next OAM position
    is committed. A frame-dependent render offset therefore flashes at the
    old position. Bake the translation here. The 64x64 cells are fixed;
    compress only the outer blade strip to keep its point inside the cell.
    """
    o = np.zeros_like(pose)
    for y, x in zip(*np.where(pose != 0)):
        nx, ny = x + dx, y + dy
        if blade_side == 'left' and x < 32 and 20 <= y <= 48:
            nx = x * (32 + dx) // 32
        elif blade_side == 'right' and x >= 32 and 20 <= y <= 38:
            nx = 32 + dx + (x - 32) * (31 - dx) // 31
        if 0 <= nx < CELL and 0 <= ny < CELL:
            o[ny, nx] = pose[y, x]
    return o


def build():
    out = [cell(k).copy() for k in range(source.height // CELL)]
    for k in IDLE + [6, 8]:
        out[k + 1] = rear(k)
    out[3] = out[2]
    out[4] = bake_attack_pivot(grounded_slash(cell(4), cell(0)), -14, 0, 'left')
    out[5] = bake_attack_pivot(cell(5), -10, 0, 'left')
    out[34] = out[35] = bake_attack_pivot(cell(34), 14, 10, 'right')
    for k in SPARE:
        out[k] = np.zeros((CELL, CELL), int)
        out[k][CELL - 1, CELL // 2] = INK
        out[k + 1] = out[k]
    for k in (28, 30, 32):
        out[k + 1] = out[k]
    # The run, strike and spin were drawn facing left and turned over by the battle. A pose that has to turn over
    # shows one frame the wrong way round when it starts and when the next one does, which looked like Aja
    # turning her back after every attack. They are stored facing right, like her other poses.
    for k in TURNED:
        out[k] = out[k][:, ::-1]
    return out


def sheet(cells):
    im = Image.fromarray(np.concatenate(cells).astype('uint8'))
    im.putpalette(source.getpalette())
    return im


if __name__ == '__main__':
    im = sheet(build())
    if '--check' in sys.argv:
        old = Image.open(DEST)
        sys.exit(0 if old.size == im.size and old.tobytes() == im.tobytes() else 'aja.png is stale')
    im.save(DEST)
