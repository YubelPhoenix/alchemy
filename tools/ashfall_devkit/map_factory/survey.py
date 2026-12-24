#!/usr/bin/env python3
"""The Kalay Survey Cavern's first two caves: the crew's camp, and the pool whose water a winch lets down and brings back. The plan is ours; the rock, sand, water
and floating pads are the Lost Age's (maps 278 to 281), chosen square by square as in salt_vein.py."""
import argparse
import numpy as np
from PIL import Image
from tla_import import MAPS
from tla_rooms import Room
import bleakwatch_rooms as R
import salt_vein as V
import aqueduct as Q

ART, NAME, W, H = 'fab_survey', 'Field_FabSurvey', 62, 38
VOID, WALL, FLOOR, WATER, LIP = 0, 1, 2, 3, 5
HIGH = 3                                   # squares of wall over a floor
ARCHES = ((22, 9), (52, 9))                # the ways on: the middle square, the first row of ground
PADS, SHELF_X = ((6, 12), (6, 13), (6, 14)), 6
WINCHES = ((16, 28), (4, 17))


def disc(m, x, z, a, b, v):
    for j, i in np.ndindex(m.shape):
        if ((i - x) / a) ** 2 + ((j - z) / b) ** 2 <= 1: m[j, i] = v


def plan():
    m = np.zeros((H, W), int)
    m[9:27, 3:29] = WATER; m[9:13, 26:29] = 0; m[24:27, 3:8] = 0; m[22:27, 25:29] = 0
    m[9:12, 3:26] = FLOOR                                                                     # the north ledge, wall to wall
    m[15:19, 3:9] = FLOOR                                                                     # the shelf in the west
    m[15:19, 24:29] = FLOOR                                                                   # the ledge with the crew's supplies
    m[26:31, 11:22] = FLOOR; m[25, 13:20] = FLOOR; m[31:33, 13:20] = FLOOR; m[33:H, 15:18] = FLOOR      # where we come in
    c = np.zeros((H, W), int); c[9:15, 45:57] = FLOOR; c[13:24, 39:60] = FLOOR; c[24:27, 41:56] = FLOOR; c[27:29, 44:52] = FLOOR; c[29:H, 46:49] = FLOOR
    c[13:15, 39:42] = 0; c[13:14, 58:60] = 0; c[22:24, 39:40] = 0; c[21:24, 58:60] = 0
    c[17:21, 53:57] = WATER                                                                   # a pool nobody has let down
    m[c > 0] = c[c > 0]; return m


def wanted(m):
    from scipy.ndimage import binary_dilation
    t = m.copy()
    for z, x in np.ndindex(H, W):
        if not m[z, x] and m[z + 1:z + 1 + HIGH, x].any(): t[z, x] = WALL
        if m[z, x] == WATER and m[z - 1, x] == FLOOR: t[z, x] = LIP
    t[binary_dilation(t > 0, np.ones((3, 3))) & (t == VOID)] = WALL
    return t


def tint(im): return im[..., 0].astype(int) * 65536 + im[..., 1].astype(int) * 256 + im[..., 2].astype(int)


def colours():
    if not colours.kept:
        g = V.picture(Room(279, 0, 0, 64, 64, None, sun=())).reshape(64, 16, 64, 16, 3).transpose(0, 2, 1, 3, 4)
        s = lambda *b: np.unique(np.concatenate([tint(g[z0:z1, x0:x1]).ravel() for x0, z0, x1, z1 in b])); common = lambda *b: (lambda v, n: v[n > 60])(*np.unique(np.concatenate([tint(g[z0:z1, x0:x1]).ravel() for x0, z0, x1, z1 in b]), return_counts=True))
        colours.kept.update(sand=common((3, 11, 6, 12), (3, 16, 6, 18), (4, 20, 5, 22), (39, 41, 41, 42)), water=common((14, 8, 19, 10), (3, 24, 6, 24), (10, 18, 12, 23)), rock=s((8, 3, 17, 6), (2, 5, 6, 8), (38, 30, 46, 31)), edge=s((14, 17, 18, 18), (1, 16, 2, 23), (3, 14, 6, 15), (3, 19, 6, 20), (3, 23, 6, 24), (8, 2, 17, 3)))
    return colours.kept


colours.kept = {}


def sources():
    if not sources.kept:
        c = colours(); sand, water = c['sand'], np.setdiff1d(c['water'], c['sand']); known = np.unique(np.concatenate([sand, water, c['rock'], c['edge'], [0]]))
        base = Room(279, 0, 0, 64, 64, None, sun=())
        for n in (278, 279, 280, 281):
            for flip in (0, 1):
                p = Room(n, 0, 0, 64, 64, None, sun=())
                if flip: p.flip()
                true = V.picture(p).copy(); p.files, p.colours = base.files, base.colours          # our map has 279's tiles: a square must look the same in them
                im = V.picture(p).reshape(64, 16, 64, 16, 3).transpose(0, 2, 1, 3, 4); v = tint(im); f, w = np.isin(v, sand).mean((2, 3)), np.isin(v, water).mean((2, 3)); lit = (im.sum(-1) > 30).mean((2, 3)); odd = 1 - np.isin(v, known).mean((2, 3))
                top = np.isin(v, water)[:, :, :6].mean((2, 3)); low = np.isin(v, water)[:, :, 10:].mean((2, 3))
                lab = np.where(lit < .02, VOID, np.where(f > .55, FLOOR, np.where((top < .15) & (low > .5) & (lit > .95) & (f < .2), LIP, np.where(w > .55, WATER, WALL))))
                sources.kept.append((p, im, lab, w, np.where(lab == FLOOR, f, 0), lit, np.where((odd > .10) | (np.abs(true.astype(int) - V.picture(p)).reshape(64, 16, 64, 16, 3).max((1, 3, 4)) > 8), 1., 0.), np.asarray(p.event)))
    return sources.kept


sources.kept = []


def fixed(): return {}


def doors(si): return np.zeros((64, 64), bool)


def cave(m):
    from pathlib import Path
    keep, key = Path('/tmp/survey_pick.npz'), wanted(m).ravel(); old = np.load(keep) if keep.exists() else None
    Q.W, Q.H, Q.sources, Q.fixed, Q.wanted, Q.doors = W, H, sources, fixed, wanted, doors
    if old is not None and old['goal'].shape == key.shape and (old['goal'] == key).all(): return old['at']
    at = Q.lay(m); np.savez(keep, goal=key, at=at); return at


def blue(q):
    """water and its foam; the rock is purple, with no more green than red"""
    a = q[..., :3].astype(int); return (a[..., 1] > a[..., 0] + 28) & (a[..., 2] > a[..., 0] + 40)


THINGS = {'stump': (279, 12, 15, 2, 2), 'roller': (279, 16, 11, 3, 1), 'crystal': (279, 39, 39, 1, 1), 'crystal2': (279, 40, 43, 1, 1)}


SUNK = (('crystal', 12, 21), ('crystal2', 13, 22), ('stump', 20, 16), ('crystal2', 22, 23), ('crystal', 6, 22), ('crystal', 15, 14), ('crystal2', 25, 21))


def furnish(p, m, S):
    from weighhouse import Bench, piece, alone
    from bleakwatch_rooms import colour as warm
    c = colours(); sand, water = c['sand'], np.setdiff1d(c['water'], np.concatenate([c['sand'], c['rock']])); b = Bench(p); b.taken |= {e >> 12 for q in p.metatiles for e in q if e and e & 1023 == 512}; src = Room(279, 0, 0, 64, 64, None, sun=())
    im = V.picture(p).reshape(H, 16, W, 16, 3).transpose(0, 2, 1, 3, 4); solid = lambda x, z, w=1, h=1, e=255: p.event.__setitem__((slice(z, z + h), slice(x, x + w)), e)
    plain = np.concatenate([np.concatenate([im[29, 15], im[29, 16]], 1), np.concatenate([im[30, 15], im[30, 16]], 1)]); bed = np.clip(plain * (.60, .64, .66), 0, 255).astype(np.uint8)
    def thing(name, x, z):
        n, a, d, w, h = THINGS[name]; q = V.shot(n, a, d, w, h).copy(); v = tint(q); q[np.isin(v, np.concatenate([sand, water])) | blue(q) & ('crystal' not in name)] = 0; q[:, :3] = 0 if name == 'roller' else q[:, :3]; q = alone(q); b.put('pad' if 'crystal' in name else 'lamp', q, x * 16, z * 16); return q
    house = Room(252, 0, 0, 60, 60, warm); lamp = alone(piece(house, 26, 21, 1, 1)); pad = V.shot(279, 9, 9, 1, 1).copy(); pad[np.isin(tint(pad), water)] = 0
    get = lambda name: (lambda t: [np.where(np.isin(tint(t), np.concatenate([sand, water]))[..., None], 0, t).astype(np.uint8)])(V.shot(*THINGS[name]))
    # the cave mouths, drawn in the row their lamplight uses: taken without the shade over them, into a row of our own
    raw = Room(279, 0, 0, 64, 64, None, sun=()); raw.art[1][:] = raw.art[2][:] = raw.blank; raw.colours[9] = raw.colours[13]; own = np.zeros((48, 48), bool)
    for z, x in np.ndindex(3, 3):
        q = raw.metatiles[int(raw.art[0][3 + z, 19 + x])]; raw.art[0][3 + z, 19 + x] = raw.metatile(tuple(e & 4095 | 9 << 12 if e >> 12 == 13 else e for e in q))
        for k, e in enumerate(q): own[z * 16 + k // 2 * 8:, x * 16 + k % 2 * 8:][:8, :8] = e >> 12 == 13
    mouth = np.dstack([V.picture(raw)[3 * 16:6 * 16, 19 * 16:22 * 16][..., :3], np.where(own, 255, 0).astype(np.uint8)]); b.palette('mouth', [mouth])
    for x, z in ARCHES: b.put('mouth', mouth, (x - 1) * 16, (z - 3) * 16)
    # the pool with its water gone: whatever shows water shows the bed
    low, x0, x1, sunk = {}, 3, 29, set()
    for z in range(9, 28):
        for x in range(2, x1 + 1):
            q = im[z, x].copy(); w = blue(q)
            if w.mean() < .01 or m[z, x] == FLOOR and w.sum() < 6: continue
            q[w] = np.tile(bed, (1, 1, 1))[(z % 2) * 16:(z % 2) * 16 + 16, (x % 2) * 16:(x % 2) * 16 + 16][w]; low[x, z] = np.dstack([q, np.full((16, 16), 255, np.uint8)])
    for name, x, z in SUNK:                                                                    # what lies on the bottom, in the bed's own dusk
        t = get(name)[0]; t = t[:t.shape[0] // 16 * 16, :t.shape[1] // 16 * 16]
        for i, j in np.ndindex(t.shape[0] // 16, t.shape[1] // 16):
            q = t[i * 16:i * 16 + 16, j * 16:j * 16 + 16]; w = (q[..., 3] if q.shape[2] > 3 else q.any(2)) > 0; low[x + j, z + i][..., :3][w] = np.clip(q[..., :3][w] * .72, 0, 255); sunk.add((x + j, z + i))
    dark = np.zeros((96, 96, 4), np.uint8); dark[..., 3] = 255; b.palette('bed', [*low.values(), dark]); b.palette('pad', [pad, *get('crystal'), *get('crystal2')]); b.palette('lamp', [lamp, *get('stump'), *get('roller')])
    p.spare, p.spare_event = {}, {}; pool = [(x, z) for z in range(9, 28) for x in range(2, 30)]
    first = p.art[2].copy()
    for (x, z), q in low.items(): b.put('bed', q, x * 16, z * 16)
    for x, z in PADS[1:] + ((7, 14),): b.put('pad', pad, x * 16, z * 16)
    lowart = p.art[2].copy(); p.art[2] = first
    for x, z in PADS: b.put('pad', pad, x * 16, z * 16)
    changed = set(low) | set(PADS) | {(7, 14)}
    for x, z in PADS: p.event[z, x] = 0

    def store():
        """both states of the pool, once everything stands: the low water at its own squares of the unused quarter, the high thirty to the right"""
        for x, z in pool:
            lip = m[z, x] == WATER and m[z - 1, x] == FLOOR; now = int(p.event[z, x]); wet = m[z, x] == WATER
            p.spare[x, z] = int(lowart[z, x]) if (x, z) in changed else int(p.art[2][z, x]); p.spare_event[x, z] = (16051 if z == 12 else 255) if lip else 255 if (x, z) in sunk else 0 if wet else now
            p.spare[x + 30, z] = int(p.art[2][z, x]); p.spare_event[x + 30, z] = now
    return b, lamp, house, thing, solid, store


def build():
    m = plan(); at = cave(m).copy(); S = sources(); p = Room(279, 0, 0, W, H, None, sun=()); empty = lambda q: all(e & 1023 in (0, 512, 544) for e in q); blank = p.blank
    at[15, 6] = at[15, 5]
    for x, z in ((4, 15), (18, 32), (52, 18), (7, 18)): at[z, x] = at[29, 15 + x % 2]          # a scrap of an edge that is not there
    for z, x in np.argwhere(m == FLOOR):                                                      # ground is never drawn as water
        si, a, b = at[z, x]
        if blue(S[si][1][a, b]).mean() > .3: at[z, x] = at[z + 1, x + 1]
    for z, x in np.ndindex(H, W):
        si, a, b = at[z, x]
        within = m[z, x] == FLOOR and m[z, x - 1] == m[z, x + 1] == m[z - 1, x] == FLOOR
        q = S[si][0]; low, mid, top = (tuple(512 if e >> 12 == 13 else e for e in q.metatiles[int(q.art[l][a, b])]) for l in range(3))      # row 13 is their lamplight and shade
        if within or m[z, x] == FLOOR and (x, z) in ((6, 15), (3, 15), (18, 33)): mid = (512,) * 4                    # the line of an edge that is not there
        p.art[0][z, x], p.art[1][z, x], p.art[2][z, x] = p.metatile(low), blank, p.metatile(tuple(t if t & 1023 not in (0, 512, 544) else a for a, t in zip(mid, top))) if not empty(mid) or not empty(top) else blank
    p.art[0][9, 58], p.art[2][9, 58] = p.art[0][0, 0], blank
    p.event = np.where(m == FLOOR, 0, 255); p.shape = np.full((H, W), p.level(0)); p.header[5:7] = 1, 2; p.shape[0, 0] = p.level(16)
    b, lamp, house, thing, solid, store = furnish(p, m, S)
    for name, x, z, w, h in (('stump', 43, 14, 2, 2), ('roller', 41, 24, 1, 1), ('crystal', 40, 17, 1, 1), ('crystal2', 41, 16, 1, 1), ('crystal', 58, 17, 1, 1), ('crystal2', 58, 18, 1, 1), ('crystal', 5, 9, 1, 1), ('crystal2', 4, 10, 1, 1), ('crystal', 28, 18, 1, 1), ('crystal2', 12, 29, 1, 1)):
        thing(name, x, z); solid(x, z, w, h)
    for x, z in ((46, 10), (55, 10), (48, 19), (51, 26), (19, 27), (13, 27), (19, 10), (10, 10)):
        assert p.event[z, x] == 0, (x, z); b.put('lamp', lamp, x * 16 + 8 - lamp.shape[1] // 2, z * 16); b.light(house, 25, 20, 3, 3, x - 1, z - 1); solid(x, z)
    store(); p.event[H - 1, 15:18] = 1; p.event[H - 1, 46:49] = 1
    for x, z in ARCHES: p.event[z - 1, x] = 2
    p.files = [p.files[0], *(b.S[k * 512:k * 512 + 512] for k in range(3)), p.files[4]]; p.colours = np.asarray(p.colours).astype(int) & 248; p.colours[0, 0] = 0; print('palette rows', sorted(b.taken), 'ours', len(b.made))
    check(p); return p, m


def grounds(p, low):
    ev = p.event.copy()
    if low:
        for (x, z), e in p.spare_event.items():
            if x < 30: ev[z, x] = 255 if e >= 1000 else e
    return ev


def check(p):
    """With the water up the pads join the shelf to the north; with it down the bed joins the south to the shelf and the supplies, and never the north."""
    from scipy.ndimage import label
    at = lambda n, x, z: n[z, x]
    for low in (0, 1):
        n, _ = label(grounds(p, low) < 40); south, shelf, north, east, camp = at(n, 16, 35), at(n, 7, 17), at(n, 22, 10), at(n, 25, 17), at(n, 47, 35); assert 0 not in (south, shelf, north, east, camp)
        assert (south == shelf == east) if low else (south != shelf and south != east), low
        assert (shelf == north) != bool(low) and south != north and at(n, 52, 10) == camp
        lost = [(int(x), int(z)) for z, x in np.argwhere((n > 0) & ~np.isin(n, [south, shelf, north, east, camp]))]; assert not lost, (low, lost)


if __name__ == '__main__':
    import ossuary as O
    O.W, O.H = W, H
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args(); p, m = build()
    if args.png:
        O.overlay(p, args.png); kept, ev = p.art[2].copy(), p.event.copy()
        for (x, z), v in p.spare.items():
            if x < 30: p.art[2][z, x] = v
        p.event = grounds(p, 1); O.overlay(p, args.png.replace('.png', '_low.png')); p.art[2], p.event = kept, ev
    if args.write:
        from tla_import import TLA
        import shutil
        print(p.write(ART, NAME, 'Our own plan in the Lost Age\'s rock and water: tools/ashfall_devkit/map_factory/survey.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz', anims=f'games/tbs/src/map/{ART}/tileset_anims.script.lz')); shutil.copy(TLA / 'map/map_279/animation.tsv', MAPS / ART / 'tileset_anims.tsv')
