#!/usr/bin/env python3
"""The Ossuary near Blackmere: three floors of burial rooms and the vault, on one map. The plan is ours. The stone is the Lost Age's old mossy ruin (maps 45 to 47),
chosen square by square as in salt_vein.py and made colder; its carved doors and dark arches are theirs too, the tombs are the first game's palace's."""
import argparse, colorsys
import numpy as np
from PIL import Image
from tla_import import MAPS
from tla_rooms import Room
import bleakwatch_rooms as R
import salt_vein as V
import aqueduct as Q

ART, NAME, W, H = 'fab_ossuary', 'Field_FabOssuary', 64, 62
VOID, WALL, FLOOR, RIM = 0, 1, 2, 4
ROOMS = ((13, 8, 20, 24), (15, 24, 18, 30), (3, 12, 10, 18), (10, 14, 13, 16), (23, 12, 30, 18), (20, 14, 23, 16), (3, 22, 10, 27), (10, 23, 13, 25), (23, 22, 30, 27), (20, 23, 23, 25),       # the hall and its four chambers
         (41, 8, 60, 13), (49, 13, 52, 30), (41, 18, 47, 24), (47, 20, 49, 22), (54, 18, 60, 24), (52, 20, 54, 22),                                                                      # the long gallery
         (12, 40, 21, 42), (9, 42, 24, 50), (12, 50, 21, 52), (15, 52, 18, 59),                                                                                                         # the last room before the door
         (41, 40, 58, 50), (38, 42, 41, 48), (58, 42, 61, 48), (48, 50, 51, 59))                                                                                                      # the vault
# The graves: the left square and the far row of each tomb, and its event; the order is that of the scene's marks.
GRAVES = [(4, 12, 40), (27, 12, 41), (4, 22, 42), (27, 22, 43), (41, 18, 45), (58, 18, 46), (42, 8, 47), (57, 8, 48), (46, 8, 49), (9, 42, 53), (22, 42, 54), (9, 46, 55), (22, 46, 56)]
DOORS = [(16, 6, 44, 3), (50, 6, 52, 5), (16, 38, 57, 1)]                 # square, the upper of the wall's two rows, event shut, event open
EXITS = [(15, 29, 3, 2), (49, 29, 3, 4), (15, 58, 3, 6), (48, 58, 3, 1)]   # left square, row, width, event


def cold(r, k, c):
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if .18 < h < .45 and s > .08: h, l, s = .30, l * .74, s * .38          # moss: old and nearly grey
    elif .55 < h < .75: h, l, s = .66, l * .66, s * .72                    # the floor: night blue
    elif .06 < h < .16: h, l, s = .11, l * .80, s * .72                    # gold: dull
    return tuple(int(v * 255) for v in colorsys.hls_to_rgb(h, l, s))


def plan():
    m = np.zeros((H, W), bool)
    for x0, z0, x1, z1 in ROOMS: m[z0:z1, x0:x1] = 1
    return m


def wanted(m):
    from scipy.ndimage import binary_dilation
    t = np.where(m, FLOOR, VOID)
    for z, x in np.ndindex(H, W):
        if not m[z, x] and m[z + 1:z + 3, x].any(): t[z, x] = WALL
    t[binary_dilation(t > 0, np.ones((3, 3))) & (t == VOID)] = RIM
    return t


def floor_colours():
    im = V.picture(Room(46, 0, 0, 64, 64, None, sun=())).reshape(64, 16, 64, 16, 3).transpose(0, 2, 1, 3, 4)[7:9, 18:22].reshape(-1, 3).astype(int); return {tuple(c) for c in im}


def sources():
    if not sources.kept:
        key = np.array([a * 65536 + b * 256 + c for a, b, c in floor_colours()])
        for n in (45, 46, 47):
            for flip in (0, 1):
                p = Room(n, 0, 0, 64, 64, None, sun=())
                if flip: p.flip()
                im = V.picture(p).reshape(64, 16, 64, 16, 3).transpose(0, 2, 1, 3, 4); v = im[..., 0].astype(int) * 65536 + im[..., 1].astype(int) * 256 + im[..., 2].astype(int); r, g, b = (im[..., k].astype(int) for k in range(3))
                floor = np.isin(v, key).mean((2, 3)); lit = (im.sum(-1) > 30).mean((2, 3)); green = ((g >= r) & (g > b) & (g - b > 8)).mean((2, 3)); lab = np.where(floor > .8, FLOOR, np.where(lit < .02, VOID, np.where((lit > .85) & (green > .8), WALL, RIM)))
                odd = ((r > g + 14).mean((2, 3)) > .03) | ((b > g + 26) & (r > g + 6)).mean((2, 3)).__gt__(.03)
                bad = odd | ((lab == RIM) & (floor > .05) & (lit > .9)) | ((lab == RIM) & (floor + green + (im.sum(-1) <= 90).mean((2, 3)) < .93)) | ((lab == FLOOR) & (floor < .999) & (floor > .8) & False)
                sources.kept.append((p, im, lab, green, floor, lit, np.where(bad, 1., 0.), np.asarray(p.event)))
    return sources.kept


sources.kept = []


def doors(si):
    """squares of theirs that show stairs, rubble, webs or a way out"""
    s = sources()[si]; lab, floor, lit = s[2], s[4], s[5]; out = np.zeros((64, 64), bool); x = np.arange(64)[::-1] if si % 2 else np.arange(64); n = 45 + si // 2
    for x0, z0, x1, z1 in {45: ((8, 5, 9, 7), (8, 8, 12, 11), (7, 12, 8, 15), (12, 12, 13, 15), (8, 16, 9, 17), (11, 16, 12, 17), (13, 10, 15, 12), (5, 13, 6, 15), (13, 16, 14, 18), (15, 22, 18, 25), (16, 24, 18, 26)), 46: ((7, 3, 10, 8), (24, 3, 29, 8), (16, 3, 17, 6), (22, 3, 24, 6), (7, 7, 11, 12), (5, 9, 7, 12), (15, 8, 17, 10), (24, 8, 27, 10), (29, 7, 34, 12), (32, 4, 34, 7), (43, 1, 47, 5), (44, 5, 57, 11), (52, 1, 57, 5), (6, 22, 8, 24), (6, 25, 15, 31), (27, 22, 46, 31)), 47: ((0, 0, 64, 30), (3, 34, 9, 42), (9, 34, 14, 40), (12, 30, 20, 44), (21, 35, 25, 40), (17, 34, 21, 38), (26, 0, 64, 64))}[n]: out[z0:z1, x[x0:x1]] = 1
    return out


def cave(m):
    from pathlib import Path
    keep, key = Path('/tmp/ossuary_pick.npz'), wanted(m).ravel(); old = np.load(keep) if keep.exists() else None
    Q.W, Q.H, Q.sources, Q.fixed, Q.wanted, Q.doors = W, H, sources, dict, wanted, doors
    if old is not None and old['goal'].shape == key.shape and (old['goal'] == key).all(): at = old['at']
    else: at = Q.lay(m); np.savez(keep, goal=key, at=at)
    return at


def overlay(p, png):
    from PIL import ImageDraw
    R.picture(p, png, 1); i = Image.open(png).convert('RGBA'); b = Image.new('RGBA', i.size, (0, 0, 0, 255)); b.alpha_composite(i); o = Image.new('RGBA', i.size); d = ImageDraw.Draw(o); b.convert('RGB').save(png)
    for z, x in np.ndindex(H, W):
        if p.event[z, x] < 40: d.rectangle((x * 16, z * 16, x * 16 + 15, z * 16 + 15), fill=(255, 0, 0, 60), outline=(255, 0, 0, 170))
    b.alpha_composite(o); b.convert('RGB').save(png.replace('.png', '_walk.png'))


def palace(x, z, w, h):
    """something standing in the first game's palace (map 0x7e), without the floor"""
    import sys
    from tla_import import ROOT
    sys.path[:0] = [str(ROOT / 'tools/qa/map_graphics')]
    import viewer
    d = viewer.Project(ROOT).load(0x7e); ox, oz = d['layers'][2][0] // 2, d['layers'][2][1] // 2; o = np.zeros((h * 16, w * 16, 4), np.uint8); art = np.concatenate([np.array(a[1], np.uint8).reshape(16, 8, 32, 8).swapaxes(1, 2).reshape(512, 8, 8) for a in d['art']])
    for j, i in np.ndindex(h, w):
        for q, e in enumerate(d['mt'][d['cells'][(z + oz + j) * 128 + x + ox + i][0] & 4095]):
            t = art[d['header'][9] * 512 + (e & 1023) - 512]; t = t[::-1] if e & 2048 else t; t = t[:, ::-1] if e & 1024 else t; y, X = j * 16 + q // 2 * 8, i * 16 + q % 2 * 8
            for a, b in zip(*np.nonzero(t)): o[y + a, X + b] = (*[int(v) for v in d['palette'][(e >> 12) * 16 + int(t[a, b])][:3]], 255)
    return o


def stone(h, l, s): return (.64, min(.86, l * .80 + .02), .10)


THINGS = {'altar': (45, 9, 8, 3, 2), 'urn': (45, 8, 8, 1, 2), 'pots': (46, 25, 8, 2, 2), 'boulder': (46, 54, 8, 2, 2), 'bits': (46, 9, 6, 2, 2), 'web': (46, 15, 8, 2, 2)}


def furnish(p, m):
    from weighhouse import Bench, piece, alone
    from bleakwatch_rooms import colour as warm
    src = {n: Room(n, 0, 0, 64, 64, None, sun=()) for n in (45, 46, 47)}; empty = lambda q: all(e & 1023 in (0, 512, 544) for e in q); solid = lambda x, z, w=1, h=1, e=255: p.event.__setitem__((slice(z, z + h), slice(x, x + w)), e)
    def thing(name, x, z, stop=True):
        """a thing of the ruin's own, off its floor onto ours"""
        n, a, b, w, h = THINGS[name]
        for j, i in np.ndindex(h, w):
            for l in (1, 2):
                q = src[n].metatiles[int(src[n].art[l][b + j, a + i])]
                if not empty(q): p.art[2][z + j, x + i] = p.metatile(q)
        if stop: solid(x, z, w, h)
    def way(n, a, b):
        """a door or a dark arch: the two rows of a wall it stands in, as squares for the lowest and the middle layer"""
        return [[p.metatile(src[n].metatiles[int(src[n].art[l][b + j, a])]) for l in (0, 1)] for j in (0, 1)]
    house, b = Room(252, 0, 0, 60, 60, warm), Bench(p); lamp = alone(piece(house, 26, 21, 1, 1)); tomb = V.hue(palace(9, 47, 2, 3), stone)
    b.palette('tomb', [tomb]); b.palette('lamp', [lamp])
    for x, z, e in GRAVES: b.put('tomb', tomb, x * 16, z * 16); solid(x, z, 2, 3, e)
    # the vault: the register on its stone, the offering, the eastern grave, the recess, and those nobody opened
    thing('altar', 48, 41); solid(48, 41, 3, 2, 54)
    for x, z, e in ((44, 41, 57), (54, 41, 57), (39, 43, 57), (59, 43, 53), (43, 46, 52), (46, 46, 52), (52, 46, 52)): b.put('tomb', tomb, x * 16, z * 16); solid(x, z, 2, 3, e)
    shut, dark = way(46, 45, 3), way(47, 7, 36); p.spare, p.spare_event = {}, {}
    for k, (x, z, e, to) in enumerate(DOORS):
        for j in (0, 1):
            for l, v in zip((0, 2), shut[j]): p.art[l][z + j, x] = v
            for l, v in zip((0, 1), dark[j]): p.spare[k * 2 + l, j] = v
        p.event[z + 1, x] = e; p.spare_event[k * 2, 1] = to
    for j in (0, 1):                                                                         # the recess in the vault's wall
        for l, v in zip((0, 1), dark[j]): p.art[2 * l][38 + j, 56] = v
    p.event[39, 56] = 55
    import viewer
    from tla_import import ROOT
    g = viewer.Project(ROOT).render(0x5f); g = np.array((g[0] if isinstance(g, tuple) else g).convert('RGB'))[23 * 16:24 * 16 + 2, 4 * 16 - 1:5 * 16 + 1].astype(int); grey = (g[..., 1] <= g[..., 0] + 10) & (g[..., 2] >= g[..., 1] - 26) & ~((g[..., 1] > g[..., 0]) & (g[..., 1] > g[..., 2] + 6))
    mark = V.hue(alone(np.dstack([g.astype(np.uint8), np.where(grey, 255, 0).astype(np.uint8)])), lambda h, l, s: (.64, l * .82, .10))      # one of Kalay's gravestones
    for x, e in ((14, 50), (18, 51)): b.put('tomb', mark, x * 16, 11 * 16 - mark.shape[0]); solid(x, 10, 1, 1, e)
    for x, z, w, e in EXITS: p.event[z, x:x + w] = e
    for name, x, z in (('urn', 13, 19), ('urn', 19, 19), ('pots', 8, 12), ('pots', 23, 12), ('pots', 8, 22), ('boulder', 23, 25), ('urn', 48, 8), ('urn', 52, 8), ('pots', 45, 18), ('boulder', 54, 22), ('urn', 14, 40), ('urn', 18, 40), ('urn', 47, 41), ('boulder', 39, 46)): thing(name, x, z)
    for name, x, z in (('web', 8, 16), ('web', 28, 16), ('web', 28, 25), ('web', 45, 22), ('web', 58, 11), ('web', 22, 48), ('web', 59, 46), ('bits', 15, 21), ('bits', 55, 10), ('bits', 12, 47), ('bits', 44, 24 - 3)): thing(name, x, z, False)
    for x, z in ((13, 12), (19, 12), (3, 16), (29, 16), (6, 26), (26, 26), (54, 9), (44, 9), (41, 23), (59, 23), (13, 51), (19, 51), (12, 43), (20, 43), (45, 44), (53, 44), (41, 49), (57, 49)):
        near = sorted(((x + i, z + j) for i in range(-2, 3) for j in range(-2, 3)), key=lambda q: abs(q[0] - x) + abs(q[1] - z)); dark_ = lambda q: all(empty(p.metatiles[int(v)]) for v in p.art[1][q[1] - 1:q[1] + 2, q[0] - 1:q[0] + 2].ravel())
        c = next((q for q in near if p.event[q[1], q[0]] == 0 and empty(p.metatiles[int(p.art[2][q[1], q[0]])]) and dark_(q) and (p.event[q[1], q[0] - 1:q[0] + 2] == 0).sum() + (p.event[q[1] - 1:q[1] + 2, q[0]] == 0).sum() >= 5), None)
        if c is None: print('no room for a lamp at', x, z); continue
        x, z = c; b.put('lamp', lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16); b.light(house, 25, 20, 3, 3, x - 1, z - 1); solid(x, z)
    p.files = [p.files[0], *(b.S[k * 512:k * 512 + 512] for k in range(3)), p.files[4]]; p.colours = np.asarray(p.colours).astype(int) & 248; p.colours[0, 0] = 0; print('palette rows', sorted(b.taken), 'ours', len(b.made))


def check(p, m):
    """every floor can be walked from its way in to everything on it, and nothing bare is out of reach"""
    from scipy.ndimage import label
    n, k = label(p.event < 40); ins = {'A': (16, 28), 'B': (50, 28), 'C': (16, 57), 'D': (49, 57)}; at = {k: n[z, x] for k, (x, z) in ins.items()}; assert len(set(at.values())) == 4 and 0 not in at.values(), at
    lost = [(int(x), int(z)) for z, x in np.argwhere((n > 0) & ~np.isin(n, list(at.values())))]; assert not lost, lost
    for e in (set(int(v) for v in np.unique(p.event)) - {255}):
        if e >= 40: assert any(0 < z < H - 1 and n[z + 1, x] for z, x in np.argwhere(p.event == e)), ('cannot be looked at from in front', e)


def build():
    m = plan(); at = cave(m).copy(); S = sources()
    for x, a in ((47, 10), (48, 12), (52, 20), (53, 22)): at[16:20, x] = at[10:14, a]          # the second floor's side doors have walls like the first's
    p = Room(46, 0, 0, W, H, cold, sun=()); empty = lambda q: all(e & 1023 in (0, 512, 544) for e in q); blank = p.blank; g = np.pad(wanted(m), 1); both = 0
    for z, x in np.ndindex(H, W):
        si, a, b = at[z, x]; q = S[si][0]; low, mid, top = (q.metatiles[int(q.art[l][a, b])] for l in range(3))
        if (g[z:z + 3, x:x + 3] == VOID).all() or (x, z) == (26, 19): low = mid = top = (512,) * 4
        both += not empty(mid) and not empty(top)
        p.art[0][z, x], p.art[1][z, x], p.art[2][z, x] = p.metatile(low), blank, p.metatile(tuple(t if t & 1023 not in (0, 512, 544) else a for a, t in zip(mid, top))) if not empty(mid) or not empty(top) else blank
    print('squares with two things', both); p.event = np.where(m, 0, 255); p.shape = np.full((H, W), p.level(0)); p.header[5:7] = 1, 2; furnish(p, m); p.shape[(p.event >= 40) & (p.event < 60)] = p.level(16)
    try: check(p, m)
    except AssertionError as e: print('CHECK', str(e)[:900]); raise
    return p, m


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args(); p, m = build()
    if args.png: overlay(p, args.png)
    if args.write: print(p.write(ART, NAME, 'Our own plan in the Lost Age\'s stone: tools/ashfall_devkit/map_factory/ossuary.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
