#!/usr/bin/env python3
"""Bring Aja's battle sheet into the game's own style, from her own two sprites.

Her battle poses come from assets/aja/battle_source.png (15 colours, no outline,
no face at this size, no rear views). Her field sprite (SPR_072) already is in
the game's style, so it supplies the palette, the head and the long hair seen
from behind. Poses, sword reach and foot positions stay as they were.

    python3 tools/dark_story/refine_aja_battle.py [--check]
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'games/tbs/src/graphics'
SOURCE, FIELD, DEST = ROOT / 'assets/aja/battle_source.png', ART / 'sprite/spr_072.png', ART / 'monster/aja.png'
CELL = 64
source = Image.open(SOURCE)
PALETTE = np.array(source.getpalette()).reshape(-1, 3)[:224].astype(int)


def near(*rgb):
    """The shared palette's closest entry; index 0 is transparent."""
    d = ((PALETTE[1:] - np.array(rgb)) ** 2 * [3, 5, 2]).sum(1)
    return int(d.argmin()) + 1


OUT = near(32, 24, 40)
HAIR = [near(112, 64, 40), near(176, 112, 56), near(224, 176, 56), near(248, 216, 104), near(248, 248, 168)]
CLOTH = [near(48, 48, 96), near(88, 88, 136), near(128, 128, 184), near(176, 176, 224), near(216, 216, 248), near(248, 248, 248)]
LEATHER = [near(72, 32, 40), near(112, 56, 56), 88, near(224, 168, 120)]   # 88: the source's own rose brown
SKIN = [near(176, 112, 88), near(224, 168, 120), near(248, 216, 176)]
STEEL = [near(136, 144, 176), near(200, 208, 232), near(248, 248, 248)]
# the source sheet's colours
WHITE, MAROON, OLIVE, GOLD, TEAL, GREY2, ROSE, KHAKI, PINK, CREAM, INK, COAL, GREY1, GREY3, SILVER = \
    15, 45, 51, 59, 86, 87, 88, 94, 131, 138, 217, 218, 220, 222, 223
HAIRISH = (GOLD, CREAM, OLIVE, KHAKI)


def count(mask, r):
    """How many set pixels lie within r of each pixel."""
    p = np.pad(mask.astype(int), r)
    return sum(np.roll(np.roll(p, y, 0), x, 1) for y in range(-r, r + 1) for x in range(-r, r + 1))[r:-r, r:-r]


def sword_of(a):
    """Thin parts: what a 3x3 opening removes, left of the body."""
    solid = a > 0
    core = count(solid, 1) == 9
    body = count(core, 1) > 0
    thin = solid & ~body
    return thin & (count(thin, 2) >= 3) & np.isin(a, (WHITE, SILVER, GREY3, GREY2, GREY1, CREAM, PINK, GOLD))


def recolour(a, sword, hair_rows):
    o = np.zeros_like(a)
    solid = a > 0
    gold = np.isin(a, (GOLD,)) | ((a == CREAM) & (count(a == GOLD, 2) >= 2))
    hair = np.isin(a, HAIRISH) & (count(gold, 2) >= hair_rows)
    edge = solid & ((np.roll(solid, -1, 1) == 0) | (np.roll(solid, -1, 0) == 0))
    flat = {WHITE: CLOTH[5], SILVER: CLOTH[4], GREY3: CLOTH[3], GREY2: CLOTH[2], GREY1: CLOTH[1], COAL: OUT, INK: OUT,
            MAROON: LEATHER[0], ROSE: LEATHER[1], PINK: LEATHER[3], KHAKI: LEATHER[2], OLIVE: LEATHER[1],
            CREAM: SKIN[2], GOLD: HAIR[2], TEAL: near(64, 72, 144)}
    for k, v in flat.items():
        o[a == k] = v
    for k, v in {CREAM: HAIR[4], GOLD: HAIR[3], KHAKI: HAIR[2], OLIVE: HAIR[1]}.items():
        o[hair & (a == k)] = v
    o[(a == ROSE) & (count(hair, 1) >= 3)] = HAIR[1]
    o[(a == PINK) & (count(hair, 1) >= 3)] = HAIR[3]
    o[(a == MAROON) & (count(hair, 1) >= 4)] = HAIR[0]
    yy = np.mgrid[:CELL, :CELL][0]
    low = np.where(solid.any(1))[0].max()
    boots = (a == COAL) & (yy > low - 18) & (count(a == COAL, 2) >= 9)
    o[boots] = LEATHER[1]
    o[boots & (np.roll(boots, 1, 1) == 0)] = LEATHER[2]
    # single stray leather pixels read as noise at this size: let them join their surroundings
    leather = np.isin(o, LEATHER)
    for y, x in zip(*np.where(leather)):
        around = o[max(0, y - 1):y + 2, max(0, x - 1):x + 2].ravel()
        if (around == o[y, x]).sum() <= 2:
            kin = around[np.isin(around, LEATHER) & (around != o[y, x])]
            if len(kin) >= 2:
                o[y, x] = np.bincount(kin).argmax()
    # light falls from the upper left: the far edge of every form goes one step darker
    ramp = {}
    for r in (HAIR, CLOTH, LEATHER, SKIN):
        for k in range(1, len(r)):
            ramp.setdefault(r[k], r[k - 1])
    dark = np.vectorize(lambda v: ramp.get(int(v), int(v)))(o)
    o = np.where(edge & ~sword, dark, o)
    o[sword] = STEEL[2]
    o[sword & ~(np.roll(sword, 1, 0))] = STEEL[2]
    o[sword & (np.roll(sword, 1, 0))] = STEEL[1]
    return o


def outline(o, sword):
    solid = (o > 0) & ~sword
    p = np.pad(solid, 1)
    ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & (o == 0)
    o = o.copy()
    o[ring] = OUT
    return o


def field(frame, y0, y1, flip):
    f = np.array(Image.open(FIELD))[frame * 32:frame * 32 + 32][y0:y1]
    f = f[:, ::-1] if flip else f
    xs = np.where((f > 0).any(0))[0]
    return f[:, xs[0]:xs[-1] + 1]


def stamp(o, part, x, y):
    h, w = part.shape
    ys, xs = np.where(part > 0)
    ok = (ys + y >= 0) & (ys + y < CELL) & (xs + x >= 0) & (xs + x < CELL)
    o[ys[ok] + y, xs[ok] + x] = part[ys[ok], xs[ok]]


def cell(k):
    return np.array(source)[k * CELL:k * CELL + CELL]


def front(k, head=None, hair_rows=4, cut=0):
    """One pose: recoloured, its small head replaced by the field sprite's."""
    a = cell(k).copy()
    sword = sword_of(a)
    if head:
        x, y, flip = head
        yy, xx = np.mgrid[:CELL, :CELL]
        a[(yy < cut) & (abs(xx - x - 6) < 9) & ~sword] = 0
    o = outline(recolour(a, sword, hair_rows), sword)
    if head:
        stamp(o, field(0, 4, 18, flip), x, y)
    return o


IDLE = [0, 12, 16, 18, 22, 26]
SPARE = [10, 14, 20, 24]         # left out of the loop so that fronts and backs fit her two 16 KB slots


def long_hair(frame):
    """The field sprite's back view, its fall of hair lengthened to battle height."""
    f = field(frame, 4, 25, False)
    gold = (PALETTE[f][..., 0] > PALETTE[f][..., 2] + 60) & (PALETTE[f][..., 0] > 140) & (f > 0)
    gold[16:] &= PALETTE[f][16:, :, 2] < 125            # not the hand beside it
    f = np.where(gold, f, 0)
    f = np.concatenate([f[:15], f[11:15], f[11:15], f[15:]])
    h, w = f.shape
    full = np.zeros((h + 2, w + 4), int)
    full[1:-1, 2:-2] = f
    # strands: darker partings that wander, a shaded right side, and an uneven gathered end
    for y in range(h + 2):
        row = np.where(full[y] > 0)[0]
        if len(row) < 4:
            continue
        if y >= 9:
            for n, x in enumerate((row[0] + 3, row[0] + 6, row[0] + 9)):
                x += ((y + 3 * n + frame) // 5) % 2
                if x < row[-1] and (y + n) % 7:
                    full[y, x] = HAIR[2] if n != 1 else HAIR[1]
            full[y, row[-1]] = HAIR[1]
        if y == row[0] - 1 or y <= 2:
            full[y, row[0]] = full[y, row[-1]] = 0
    for n in range(7):
        y = h - n
        row = np.where(full[y] > 0)[0]
        if len(row):
            left, right = (6 - n) // 2 + 1, (7 - n) // 2
            full[y, row[:left]] = 0
            full[y, row[len(row) - right:] if right else []] = 0
    return outline(full, np.zeros(full.shape, bool))


def rear(k, hair, x, y, cut=16):
    """The same stance from behind: the mirrored body, the head and back under her long hair."""
    a = cell(k)[:, ::-1].copy()
    sword = sword_of(a[:, ::-1])[:, ::-1]
    top = a[:cut]
    top[~sword[:cut]] = 0
    o = outline(recolour(a, sword, 4), sword)
    stamp(o, long_hair(hair), x, y)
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
    for n, k in enumerate(IDLE):
        out[k] = front(k, (34, 4, False), cut=16)
        out[k + 1] = rear(k, 2 if n < 3 else 14, 15, 3)
    out[6], out[7] = front(6, (34, 4, False), cut=15), rear(6, 2, 15, 3)
    out[8], out[9] = front(8, (36, 6, False), cut=17), rear(8, 2, 13, 5, 18)
    for k in (2, 34):
        out[k] = out[k + 1] = front(k, (8, 4, True), cut=14)
    out[4] = bake_attack_pivot(grounded_slash(front(4, (41, 5, True), cut=15), out[0]), -14, 0, 'left')
    out[5] = bake_attack_pivot(front(5), -10, 0, 'left')
    out[34] = out[35] = bake_attack_pivot(out[34], 14, 10, 'right')
    for k in SPARE:
        out[k] = np.zeros((CELL, CELL), int)
        out[k][CELL - 1, CELL // 2] = OUT
        out[k + 1] = out[k]
    for k in (28, 30, 32):
        out[k] = out[k + 1] = front(k)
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
