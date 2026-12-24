#!/usr/bin/env python3
"""The Forbidden Sanctum: floors of old stone hanging over nothing, Weyard's on the left and Nereth's on the right, each the other in a mirror.

Two rooms of paired statues, one above the other, and the sealed chamber past them. Every square is one of the Lost Age's Anemos ruin (map 227); the plan is ours,
its right half is the left one turned over and put in Nereth's moonlight, and only the holes differ (scene/forbidden_sanctum.inc has the same squares).
In the game the squares count from the left floor's edge, six less than here. The bridges that build themselves lie in the last quarter of the map, where no layer looks.
"""
import argparse, ctypes, subprocess
from pathlib import Path
import numpy as np
from tla_rooms import Room
import bleakwatch_rooms as R
from salt_vein import picture, hue, shot

ART, NAME, W, H, N = 'fab_forbidden_sanctum', 'Field_FabForbiddenSanctum', 27, 46, 227
VOID, FACE, FLOOR = 0, 1, 2
# Each room: its first row, then its six rows, left half and right. O a hole, * where the statue belongs, S where it starts.
ROOMS = ((28, ('....*. .*....', '...... ......', '...... O.....', '..S.O. ...S..', '...O.. .O....', '...... ......')),
         (16, ('..*... ...*..', '...... ...O.O', '.OOO.. O.....', '....O. .O....', '...S.. ..S...', '...... ......')))
LEFT, RIGHT, MIDDLE = 6, 15, 13
BRIDGES = ((25, 34), (13, 22))                                              # rows, the near one first


def plan():
    m = np.zeros((H, W), bool)
    for z, _ in ROOMS: m[z:z + 6, 6:12] = m[z:z + 6, 15:21] = 1; m[z + 6:z + 9, 6:21] = 1
    m[37:42, 12:15] = 1                                                     # the way in
    m[4:13, 9:18] = 1; m[4, 9] = m[4, 17] = m[12, 9] = m[12, 17] = m[4, 10] = m[4, 16] = 0
    return m


def wanted(m):
    t = np.where(m, FLOOR, VOID)
    for z in range(1, H):
        for x in range(W):
            if not m[z, x] and (m[z - 1, x] or m[max(0, z - 2), x]): t[z, x] = FACE      # the stone under a floor's near edge
    return t


def lay(m):
    p = Room(N, 0, 0, 64, 64, None, sun=()); im = picture(p).reshape(64, 16, 64, 16, 3).transpose(0, 2, 1, 3, 4); r, g, b = (im[..., k] for k in range(3)); lit = im.sum(-1) > 60
    pale = ((abs(r - g) < 40) & (b > 120)).mean((2, 3)); gold = ((r > b + 40) & lit).mean((2, 3)); lab = np.where(pale > .5, FLOOR, np.where(gold > .25, FACE, VOID))
    use = [(z, x) for z in range(13, 26) for x in range(20, 46) if not ((z, x) in ())]
    grey = ((r < 150) & (r > 70) & (abs(r - g) < 14) & (abs(g - b) < 26)).mean((2, 3)); use = [q for q in use if not (lab[q] == FLOOR and grey[q] > .05)] + [(30, 5)]
    goal = wanted(m); L, G = np.pad(lab, 2), np.pad(goal, 2); K = len(use); near = [(a, c) for a in range(-2, 3) for c in range(-2, 3)]; wt = [{0: 300, 1: 70, 2: 12}[max(abs(a), abs(c))] for a, c in near]
    hood = np.array([[L[z + 2 + a, x + 2 + c] for a, c in near] for z, x in use]); cost = np.zeros((H * W, K), np.float32)
    want = np.array([[G[z + 2 + a, x + 2 + c] for a, c in near] for z in range(H) for x in range(W)])
    for j in range(25): cost += wt[j] * (want[:, j, None] != hood[None, :, j])
    T = np.array([im[q] for q in use], np.float32).reshape(K, -1)
    def beside(dz, dx):
        a = np.array([im[(z + dz) % 64, (x + dx) % 64] for z, x in use], np.float32).reshape(K, -1); c = np.array([im[z - dz, x - dx] for z, x in use], np.float32).reshape(K, -1)
        d = lambda u, v: ((u ** 2).sum(1)[:, None] + (v ** 2).sum(1)[None] - 2 * u @ v.T) / u.shape[1]
        return np.ascontiguousarray((150 * np.minimum(1, np.sqrt(np.maximum(np.minimum(d(a, T), d(T, c)), 0)) / 42)).astype(np.float32))
    so = '/tmp/salt_vein.so'; subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', so, str(Path(__file__).with_name('salt_vein.c')), '-lm'], check=True); f = ctypes.CDLL(so).solve; f.restype = ctypes.c_double
    P = lambda a: a.ctypes.data_as(ctypes.c_void_p); fr, fd = beside(0, 1), beside(1, 0); cost = np.ascontiguousarray(cost); best = (9e99, None)
    for s in range(6):
        pick = np.zeros(H * W, np.int32); v = f(H, W, K, P(cost), P(fr), P(fd), P(pick), 300, ctypes.c_double(60), ctypes.c_ulonglong(3 + s)); best = min(best, (v, pick), key=lambda t: t[0])
    print('squares', K, 'fit', round(best[0])); return p, np.array(use)[best[1].reshape(H, W)]


def gold_rim(p, q):
    im = picture(p)[q[0] * 16:q[0] * 16 + 6, q[1] * 16:q[1] * 16 + 16]; return ((im[..., 0] > im[..., 2] + 60)).any(0).mean()


def moonlit(c):
    import colorsys
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if l < .06: return tuple(c)
    r, g, b = colorsys.hls_to_rgb(.735 if s > .3 else .69, l * (.80 if s > .3 else .78), .34 if s > .3 else .30); return int(r * 255), int(g * 255), int(b * 255)


def build():
    m = plan(); p, at = lay(m)
    for z, _ in ROOMS: at[z, 7] = at[z, 8]; rim = max((tuple(at[z, x]) for x in range(8, 11)), key=lambda q: gold_rim(p, q)); at[z, 8:11] = rim; at[z + 6, 12] = at[z + 6, 13] = rim                       # no corner in the middle of an edge
    out = Room(N, 0, 0, W, H, None, sun=())
    flip = lambda q: (q[1] ^ 1024 if q[1] else 0, q[0] ^ 1024 if q[0] else 0, q[3] ^ 1024 if q[3] else 0, q[2] ^ 1024 if q[2] else 0)
    used = {e >> 12 for l in range(3) for z in range(H) for x in range(W) for e in p.metatiles[int(p.art[l][tuple(at[z, x])])] if e}
    free = [r for r in (1, 2, 6, 7, 8, 10, 11, 4, 9, 0, 3, 5) if r not in used]; other = {r: free.pop(0) for r in sorted(used)}; print('rows', other)
    for a, b in other.items(): out.colours[b] = [moonlit(c) for c in p.colours[a]]
    moon = lambda q: tuple((e & 4095 | other[e >> 12] << 12) if e else 0 for e in q)
    def square(l, z, x):
        """the left half as laid; the right half its mirror image under the moon; the middle column one half of each"""
        q = p.metatiles[int(p.art[l][tuple(at[z, x if x <= MIDDLE else 2 * MIDDLE - x])])]
        if x < MIDDLE: return q
        f = moon(flip(q)); return f if x > MIDDLE else (q[0], f[1], q[2], f[3])
    for l in range(3):
        for z, x in np.ndindex(H, W): out.art[l][z, x] = out.metatile(square(l, z, x))
    out.event = np.where(m, 0, 255); out.shape = np.full((H, W), out.level(0)); out.header[5:7] = 1, 2
    # The bridge: one square wide, its left edge a floor's left edge and its right the same turned over.
    out.spare = {}; edge = [tuple(at[z, 6]) for z in range(29, 33)]
    for k, (a, b) in enumerate(BRIDGES):
        for z in range(a, b):
            for l in range(3):
                q = p.metatiles[int(p.art[l][edge[z % 4]])]; f = moon(flip(q)); out.spare[l * 2 + k * 6, z - a] = out.metatile((q[0], f[1], q[2], f[3]))
    furnish(out, m)
    out.art = [a[:, 6:21].copy() for a in out.art]; out.event, out.shape, out.w = out.event[:, 6:21].copy(), out.shape[:, 6:21].copy(), 15            # one screen wide: both statues are always in sight
    out.ground_twice = True; return out, m[:, 6:21]


def furnish(p, m):
    from weighhouse import Bench, alone
    b = Bench(p); b.taken |= {int(e) >> 12 for q in p.spare.values() for e in p.metatiles[q] if e}
    hole = shot(230, 8, 5, 1, 1); plate = shot(N, 21, 9, 1, 1)
    for im in (hole, plate): 
        y, x = np.mgrid[:16, :16]; im[((x - 7.5) ** 2 + (y - 7.5) ** 2) > 58, 3] = 0
    night = lambda im: np.dstack([np.array([[moonlit(c) for c in r] for r in im[..., :3]], np.uint8), im[..., 3]]); tree = shot(N, 24, 9, 3, 2); b.palette('marks', [hole, hole, plate, night(hole), night(plate)])
    b.taken.add(12)
    def cut(n, x, z, w, h, keep): im = shot(n, x, z, w, h); q = [im[..., k].astype(int) for k in range(3)]; im[~keep(*q), 3] = 0; return alone(im)
    red = lambda r, g, b_: (r > g + 34) & (g < 170) & (b_ < 130) & ~((r > 190) & (g > 130))
    from scipy.ndimage import binary_fill_holes
    def solid_(im): im[..., 3] = binary_fill_holes(im[..., 3] > 0) * 255; return im
    pillar, broken = solid_(cut(231, 36, 29, 1, 3, red)), solid_(cut(231, 42, 29, 1, 3, red)); tablet = shot(232, 11, 28, 3, 2)[8:].copy(); tablet = shot(232, 11, 8, 3, 3)[8:41]; block = shot(231, 36, 36, 1, 2)[:31]
    dusk = {id(i): night(i) for i in (pillar, broken, tablet, block)}; b.palette('stone', [pillar, broken, tablet, block, block]); b.palette('stone by moon', [*dusk.values(), dusk[id(block)]])
    def put(im, x, z, dy=0): half = x > MIDDLE; b.put('stone by moon' if half else 'stone', dusk[id(im)][:, ::-1] if half else im, x * 16 + (16 - im.shape[1]) // 2 * (im.shape[1] < 16), z * 16 + dy)
    foot = lambda im, x, z: put(im, x, z + 1 - -(-im.shape[0] // 16), -im.shape[0] % 16)
    for x, im in ((10, pillar), (16, broken)): foot(im, x, 7); p.event[7, x] = 255
    cut2 = tablet.copy(); cut2[:, :24, 3] = 0; left = tablet.copy(); left[:, 24:, 3] = 0; right = night(tablet); right[:, :24, 3] = 0
    b.put('stone', left, 12 * 16, 4 * 16 + 8); b.put('stone by moon', right, 12 * 16, 4 * 16 + 8); p.event[4:7, 12:15] = 51
    for x, z, e in ((9, 36, 50), (8, 24, 53), (18, 24, 54)): foot(block, x, z); p.event[z, x] = e; p.event[z - 1, x] = 255                              # nobody stands on its face
    for x, z in ((3, 19), (23, 19), (4, 32), (22, 32), (6, 8), (20, 8), (8, 41), (18, 41), (2, 26), (24, 26)): foot(block, x, z)             # what is left of other floors
    spots = []
    for z, rows in ROOMS:
        for j, row in enumerate(rows):
            for i, c in enumerate(row.replace(' ', '')):
                x = (LEFT if i < 6 else RIGHT) + i % 6
                if c in 'O*': im = {'O': hole, '*': plate}[c]; b.put('marks', night(im) if i > 5 else im, x * 16, (z + j) * 16)
                if c == 'O': p.event[z + j, x] = 255
                if c in '*S': spots.append((c, x, z + j))
    print('statues and plates', spots)
    p.event[41, 12:15] = 1
    p.shape[(p.event >= 40) & (p.event < 60)] = p.level(16)
    p.files = [p.files[0], *(b.S[k * 512:k * 512 + 512] for k in range(3)), p.files[4]]; p.colours = np.asarray(p.colours).astype(int) & 248; print('palette rows', sorted(b.taken))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args(); p, m = build()
    if args.png: R.picture(p, args.png, 1)
    if args.write: print(p.write(ART, NAME, 'Our own plan in the Lost Age\'s stone: tools/ashfall_devkit/map_factory/sanctum.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
