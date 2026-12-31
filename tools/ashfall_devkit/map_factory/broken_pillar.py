#!/usr/bin/env python3
"""The Broken Pillar: the mine under Cinderpost, and at the end of it the great stone of black glass that Vaelen has had dug free (docs/obsidian-story.md).

Two streams of fire cross the way. The crust on them carries a person once and then breaks and sinks; when all of it has gone in, the stream sets, and there is a way over for good.
`plan()` is that puzzle, and `ways()` proves that it can be done. `broken_pillar.py [--png OUT.png] [--write]`; --write also makes scene/pillar_plan.inc."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import deepberth as D
import glass_cave as V
import last_quays as L
from cinderpost import ROCK, basalt, art, recolour, over, glass, far
import mine_things as T

W, H = 40, 64
ROOMS = ((3, 8, 37, 20, 3), (16, 17, 24, 26, 1.5), (6, 24, 31, 39, 3), (17, 37, 23, 46, 1.5), (9, 44, 31, 59, 3.5), (17, 56, 23, 66, 1.5), (29, 33.5, 37, 38.5, 2))
WAYS = (((20.5, 66), (20, 58), (19.5, 52)), ((20.5, 47), (20.6, 42), (19.6, 38), (19.5, 33)), ((18.5, 27), (20, 23), (20, 18), (14, 14), (9.5, 11), (9.5, 8)), ((20, 18), (26, 15), (31, 12), (31, 8)), ((21, 36.6), (28, 36.4), (34, 36)))
# '#' crust that breaks, '.' fire. Each field stands with its left top square at `at`; the way on and the way off are rock that carries, above and below it
FIELDS = (dict(at=(18, 48), rows=('##E#', '##.#', '####', '#S..')), dict(at=(17, 28), rows=('#E##..', '#.##..', '######', '####.#', '##S###')))
CHEST = (35, 35)
PILLAR = (15, 1, 25, 10)                                              # the stone, in the middle of the back wall
GATE, UP = (9, 8), (30, 8)                                            # left squares: down to the altar, and up to the seal
SPARE = (0, 56)                                                       # squares nobody sees, where the pieces that come and go are kept


def plan(f):
    x0, z0 = f['at']; g = {(x0 + x, z0 + z): c for z, r in enumerate(f['rows']) for x, c in enumerate(r) if c != '.'}; s = next(p for p, c in g.items() if c == 'S'); e = next(p for p, c in g.items() if c == 'E'); return set(g), s, e


def ways(f):
    cells, s, e = plan(f); n = [0]
    def go(c, seen):
        if len(seen) == len(cells): n[0] += c == e; return
        for q in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)):
            if q in cells and q not in seen: go(q, seen | {q})
    go(s, frozenset([s])); return n[0]


def stone():
    """what the mountain grew round: a slab of glass twice as high as a house, broken off slantwise"""
    x0, z0, x1, z1 = PILLAR; w, h = (x1 - x0) * 16, (z1 - z0) * 16; Z, X = np.mgrid[:h, :w]; a = art(209, (22, 25, 26, 27)); a = np.concatenate([a, a[:, ::-1]], 1).repeat(2, 0).repeat(2, 1); a = np.tile(a, (h // a.shape[0] + 1, w // a.shape[1] + 1, 1))[:h, :w]
    a = recolour(a, lambda q, l, s: (.76, float(np.clip(.10 + .30 * max((l - .22) / .5, 0) + .42 * max((l - .22) / .5, 0) ** 3, .05, .82)), .34)); n = np.random.default_rng(6); j = gaussian_filter(n.standard_normal(w), 5); j /= j.std()
    left, right = 26 - Z * .10 + np.sin(Z / 13.) * 2, w - 26 + Z * .10 + np.sin(Z / 17. + 1) * 2; broken = 14 + (X * .42) + j[X] * 5 - 22 * ((X > w * .30) & (X < w * .46)); on = (X > left) & (X < right) & (Z > broken); a[~on] = 0
    mid = (left + right) / 2 + 14 + np.interp(Z, (0, 40, 62, 90, 118, 144), (-10, 4, -6, 8, 0, 10)); shade = on & (X > mid); a[shade, :3] = (a[shade, :3] * .62).astype(np.uint8) & 248; ridge = on & (np.abs(X - mid) < 1.2); a[ridge, :3] = (144, 112, 184)
    cut = on & (Z < broken + 7); a[cut, :3] = np.clip(a[cut, :3] * .5 + np.array((104, 92, 124)), 0, 248).astype(np.uint8) & 248
    from scipy.ndimage import distance_transform_edt as edt
    a[on & (edt(on) < 1.6), :3] = (24, 8, 40); k = np.random.default_rng(9).integers(0, 7, w // 6 + 1).repeat(6)[:w]; off = Z > h - 2 - k[X]; a[off] = 0; foot = on & (Z > h - 14) & ~off; a[foot, :3] = (a[foot, :3] * .55).astype(np.uint8) & 248; return a


def bars():
    """the gate that comes down: the iron posts of the Lockworks, side by side"""
    size = D.W, D.H; from lockworks import cell; D.W, D.H = size
    p = cell(261, 11, 17); a = np.zeros((40, 32, 4), np.uint8); on = p[..., 3] > 0
    for x in range(2, 32, 6):
        a[0:40, x:x + 3] = (72, 68, 84, 255); a[0:40, x] = (136, 130, 150, 255); a[0:40, x + 2] = (32, 28, 40, 255)
    for z in (6, 24): a[z:z + 4] = (88, 84, 100, 255); a[z] = (150, 144, 164, 255); a[z + 3] = (32, 28, 40, 255)
    return a


def compose():
    V.FEW = True; noise = V.noises(W, H, 44); m = V.rooms(W, H, ROOMS, noise); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; lava = np.zeros(m.shape, bool)
    for f, (a, b) in zip(FIELDS, ((47, 53), (27, 34))): e = noise(9) * .12; lava |= (Z > a + e) & (Z < b + e) & (X < 31.2)
    lava |= np.hypot((X - 5) / 4.4, (Z - 17.8) / 2.6) + noise(8) * .05 < 1; lava |= np.hypot((X - 34.8) / 3.6, (Z - 17.8) / 2.8) + noise(8) * .05 < 1; lava |= far(X, Z, (((5.5, 7), (5.5, 17)), ((35.5, 7), (35.5, 17)))) + .07 * np.sin(Z * np.pi) < .85
    keep = V.rooms(W, H, ((13, 46, 27, 54, 0.1), (9, 26, 31, 35, .1)), noise, 0); low, up = V.cave(W, H, m, lava, WAYS, noise); lava &= m; low = V.light(low, lava); high = np.zeros_like(low)
    ev = np.where((up | lava).reshape(H, 16, W, 16).mean((1, 3)) > .42, 255, 0)
    for x in (5, 35):
        f = max(int(np.argmin(up[7 * 16 - 40:14 * 16, x * 16 + q])) + 7 * 16 - 40 for q in (4, 12)); T.spout(low, x - .5, f + 4, lambda h, l, s: glass(h, l * .92, s))
    for x, w_, z in ((12, 3, 9), (26, 3, 9), (7, 4, 25), (25, 4, 25), (10, 3, 45), (25, 3, 45)):
        f = min(int(np.argmin(up[z * 16 - 60:z * 16 + 90, x * 16 + q])) + z * 16 - 60 for q in range(2, w_ * 16, 8)); T.shoring(low, x, f + 1, w_)
    T.rails(low, ('v', 21, 59, 63), ('v', 21, 54, 58), ('v', 21, 36, 45), ('h', 36, 23, 30), ('v', 21, 16, 25)); T.rails(low, ('h', 36, 22, 22))
    a = V.light(stone_full(), np.zeros((H * 16, W * 16), bool)); over(low, a[PILLAR[1] * 16:PILLAR[3] * 16, PILLAR[0] * 16:PILLAR[2] * 16], PILLAR[0] * 16, PILLAR[1] * 16); ev[8:PILLAR[3], PILLAR[0] + 1:PILLAR[2] - 1] = 255
    for x, z in (GATE, UP):
        foot = max(int(np.argmin(up[z * 16 - 60:z * 16 + 60, x * 16 + q])) + z * 16 - 60 for q in (4, 16, 28)); foot = (foot + 15) // 16 * 16; V.mouth(low, x, foot); f = foot // 16; ev[f - 4:f, x - 1:x + 3] = 255; ev[f, x:x + 2] = 0; ev[f - 1, x:x + 2] = 2 if (x, z) == GATE else 3; print('mouth', x, f - 1)
    for i, f in enumerate(FIELDS):
        cells, s, e = plan(f)
        for x, z in cells: over(low, V.plate(x, z), x * 16, z * 16); ev[z, x] = 0
        over(low, V.plate(s[0], s[1] + 1, True), s[0] * 16, s[1] * 16 + 16); ev[s[1] + 1, s[0]] = 0
        for x in range(W):                                            # nobody steps on from beside it
            if x != s[0] and ev[s[1] + 1, x] == 0: ev[s[1] + 1, x] = 255
            if ev[e[1] - 1, x] == 0: ev[e[1] - 1, x] = 255
    todo = []; stuff = {'barrel': L.item(L.BARREL), 'crate': L.item(D.CRATE), 'crates': L.item(D.CRATES), 'wood': L.item(L.WOODPILE)}
    for x, z in ((16, 14), (27, 13), (9, 26), (29, 26), (16, 41), (12, 47), (27, 47), (12, 56), (28, 56), (8, 37), (33, 35)):
        if ev[z, x] == 0: todo.append((z + 1, x - .5, z + 1 - 44 / 16, T.bowl())); ev[z, x] = 255
        else: print('no fire', x, z)
    for i, (x, z) in enumerate(((10, 14), (29, 15), (24, 13), (11, 38), (7, 35), (28, 38), (10, 54), (28, 54), (13, 58), (25, 25))):
        a = T.boulder(); a = a[:, ::-1] if i % 2 else a
        if (ev[z, x:x + 2] == 0).all(): todo.append((z + 1, x, z + 1 - a.shape[0] / 16, a)); ev[z, x:x + 2] = 255
        else: print('no boulder', x, z)
    # the scaffold they dug it out from: ladders against the stone, and what fell
    for x, z in ((17, 9), (22, 9)): over(high, V.light(T.ladder(), np.zeros((T.ladder().shape[0], 16), bool)), x * 16, z * 16 - 34)
    for k, x, z in (('crates', 12, 12), ('barrel', 14, 11), ('barrel', 26, 11), ('wood', 28, 10), ('crate', 15, 55), ('wood', 24, 55), ('barrel', 25, 55), ('crates', 11, 36), ('barrel', 14, 37), ('wood', 30, 34), ('crate', 25, 45), ('barrel', 15, 45), ('crate', 28, 25), ('wood', 12, 25)):
        a = T.pile() if k == 'crates' else recolour(stuff[k], lambda h, l, s: (h, l * .74, s * .8)); w = (a.shape[1] + 15) // 16
        if (ev[z, x:x + w] == 0).all(): todo.append((z + 1, x, z + 1 - a.shape[0] / 16, a)); ev[z, x:x + w] = 255
        else: print('no room for', k, x, z)
    for k, x, z in (('one', 17, 12), ('stack', 24, 12), ('two', 11, 16), ('one', 28, 14), ('two', 26, 17), ('stack', 14, 17), ('one', 26, 37), ('stack', 13, 35), ('one', 10, 25), ('two', 26, 25), ('one', 16, 46), ('stack', 26, 45), ('two', 17, 57), ('one', 32, 34), ('one', 22, 15), ('two', 15, 10), ('stack', 18, 10), ('one', 22, 10), ('stack', 24, 10)):
        a = art(213, (*ROCK[k], ROCK[k][0] + 1, ROCK[k][1] + 1), (0, 1)); r, g, b = (a[..., i].astype(int) for i in range(3)); a = a.copy(); a[~(r > b + 24)] = 0
        if ev[z, x] == 0: todo.append((z + 1, x, z, recolour(a, basalt))); ev[z, x] = 255
        else: print('no room for', k, x, z)
    for _, x, z, a in todo:
        s = np.zeros_like(low); q = a.copy(); q[:a.shape[0] // 2] = 0; over(s, q, int(x * 16) + 4, int(z * 16) + 3); k = (s[..., 3] > 0) & ~up; low[k, :3] = (low[k, :3] * .66).astype(np.uint8) & 248
    for _, x, z, a in sorted(todo, key=lambda q: q[0]): over(high, V.light(np.pad(a, ((0, 0), (0, 0), (0, 0))), np.zeros(a.shape[:2], bool)), int(x * 16), int(z * 16))
    ev[CHEST[1], CHEST[0]] = 100; ev[H - 1, ev[H - 1] == 0] = 1; hold = [((x, plan(f)[2][1] - 1), 0) for f in FIELDS for x in (plan(f)[2][0],)]
    for (x, z), v in hold: ev[z, x] = v                               # shut until the stream has set (scene/obsidian.c), but reached
    print('squares', V.reach(ev, (20, 61)))
    for (x, z), v in hold: ev[z, x] = 255
    sx, sz = SPARE                                                    # fire by its place in the pattern; crust; rock that carries; the gate up and the gate down
    for z in range(2):
        for x in range(2):
            for k, a, v in ((0, V.lava_square(x, z), 255), (2, V.plate(x, z), 0), (4, V.plate(x, z, True), 0)): low[(sz + z) * 16:(sz + z) * 16 + 16, (sx + k + x) * 16:(sx + k + x) * 16 + 16] = a; ev[sz + z, sx + k + x] = v
    gx, gz = GATE[0], next(z for z in range(H) if ev[z, GATE[0]] == 2); up_ = low[(gz - 2) * 16:(gz + 1) * 16, gx * 16:gx * 16 + 32].copy(); down = up_.copy()                                        # the bars themselves stand before whoever is behind them: the upper layer, below
    for k, a, v in ((0, up_, 2), (2, down, 45)): low[(sz + 3) * 16:(sz + 6) * 16, (sx + k) * 16:(sx + k) * 16 + 32] = a; ev[sz + 3:sz + 6, sx + k:sx + k + 2] = 255; ev[sz + 5, sx + k:sx + k + 2] = v
    global GATE_ROW; GATE_ROW = gz; return low, high, ev


def stone_full():
    a = np.zeros((H * 16, W * 16, 4), np.uint8); over(a, stone(), PILLAR[0] * 16, PILLAR[1] * 16); return a


def inc():
    o = ['/* Made by tools/ashfall_devkit/map_factory/broken_pillar.py: the two streams under Cinderpost. A row of a field is a bit for each square of crust, the leftmost lowest. */', f'enum {{ PILLAR_SPARE_X = {SPARE[0]}, PILLAR_SPARE_Z = {SPARE[1]}, PILLAR_GATE_X = {GATE[0]}, PILLAR_GATE_Z = {GATE_ROW} }};', 'static const struct PillarField { u8 left, top, wide, high, onX, offX, count, rows[5]; } sFields[2] = {']
    for f in FIELDS:
        cells, s, e = plan(f); x0, z0 = f['at']; rows = [sum(1 << i for i, c in enumerate(r) if c != '.') for r in f['rows']]; o.append(f"    {{{x0}, {z0}, {len(f['rows'][0])}, {len(rows)}, {s[0]}, {e[0]}, {len(cells)}, {{{', '.join(map(str, rows))}}}}},")
    return '\n'.join(o + ['};', ''])


if __name__ == '__main__':
    from tla_pieces import Canvas, pack
    D.W, D.H = W, H; L.W, L.H = W, H
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args(); print('ways over', [ways(f) for f in FIELDS]); assert all(ways(f) for f in FIELDS)
    low, high, ev = compose(); D.W, D.H = W, H; high[high[..., 3] == 0] = 0
    if a.draft: im = low.copy(); over(im, high, 0, 0); im = im[..., :3]; Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); raise SystemExit
    D.sink(low, high, ev); over(high, V.light(bars(), np.zeros((40, 32), bool)), (SPARE[0] + 2) * 16, (SPARE[1] + 3) * 16 + 8); low, high = D.balance(low, high, 1498); c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 13)
    if a.png: im = D.picture(c, np.zeros((H * 16, W * 16, 3), np.uint8)); Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write:
        print(pack(c, 'fab_broken_pillar', 'Field_FabBrokenPillar', 'Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/broken_pillar.py', (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), split=True)); (Path(__file__).resolve().parents[3] / 'games/tbs/src/scene/pillar_plan.inc').write_text(inc())
