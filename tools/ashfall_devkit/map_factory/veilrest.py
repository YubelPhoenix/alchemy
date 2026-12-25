#!/usr/bin/env python3
"""Veilrest, the refuge in the hills northwest of Xian: a village under a long bent cliff, round the garden that grows its medicine.

Built by town_forge.py from whole pieces of The Broken Seal: houses, well, rock and trees of Vault and Vale, steps of Bilibin. The inn is Vale's: Vault's has a hole in its roof, and the author wants none of it. Drawn again 25 December 2026: the first one
had roads with square corners, a cliff as straight as a ruler that could be walked on, and doors away from their houses. The story needs (gaol.c): infirmary and kitchen
above, family, provisioner and lodging below, the well, two beds of herbs and the packing basket.     veilrest.py --png OUT.png [--write]"""
import argparse
import numpy as np
import town_forge as T
from town_forge import whole, recolour, view, shades

W, H = 42, 40
T.D.TEXTURE['veilrest'] = 91, (33, 35), .105, .52, .30
T.bare(17, ((4, 100, 14, 140), (200, 130, 226, 150), (300, 330, 330, 345), (150, 70, 176, 78), (222, 70, 250, 78), (314, 100, 372, 110), (346, 296, 356, 330)))
T.bare(3, ((300, 100, 312, 160), (290, 215, 298, 240), (200, 185, 230, 200), (296, 200, 302, 230), (256, 480, 262, 530), (150, 520, 156, 540), (140, 150, 150, 165), (280, 60, 290, 80)))


# ---------------------------------------------------------------- the light: a shaded valley in the morning
def home(h, l, s): return h, l * .96, s * .84
def leaf(h, l, s): return h, l, s
def rock(h, l, s): return None if .17 < h < .5 and s > .35 else (.095, l * .92, min(s, .5) * .66)
def herb(h, l, s): return (.33, min(.8, l * 1.1), s * .8)
def strip(): return recolour(view(17)[476:511, 80:176].copy(), rock)
def steps(): return recolour(view(31)[22:70, 208:240].copy(), lambda h, l, s: (.10, l * .95, min(s, .5) * .7))


PIECES = {                                                           # map, box in pixels, what to clear of its neighbours, colours
    'infirmary': (17, (64, 10, 196, 130), ((0, 0, 15, 130), (64, 0, 100, 24), (112, 84, 132, 110)), home), 'cottage': (17, (358, 246, 442, 338), ((0, 64, 12, 92), (0, 0, 30, 5)), home),
    'kitchen': (3, (190, 160, 297, 274), ((0, 60, 3, 114),), home), 'shop': (3, (150, 456, 266, 545), ((55, 0, 116, 10), (0, 38, 8, 90)), home), 'inn': (3, (278, 544, 426, 657), ((133, 0, 148, 113), (112, 98, 148, 113)), home),
    'well': (17, (110, 382, 146, 416), (), leaf), 'boulder': (17, (352, 114, 386, 144), (), rock), 'boulder_b': (17, (206, 474, 242, 506), (), rock),
    'pine': (17, (6, 56, 42, 113), (), leaf), 'pine_b': (17, (54, 200, 90, 254), ((0, 44, 15, 54), (27, 46, 36, 54)), leaf), 'pine_c': (17, (120, 312, 154, 365), (), leaf), 'pine_d': (17, (312, 360, 344, 411), (), leaf),
    'red': (17, (358, 152, 394, 206), ((0, 44, 14, 54), (26, 44, 36, 54)), leaf), 'oak': (17, (183, 6, 250, 78), ((41, 56, 67, 72),), leaf), 'oak_b': (17, (248, 438, 314, 510), ((40, 58, 66, 72),), leaf), 'fern': (17, (38, 480, 57, 497), (), herb),
    'sack': (3, (175, 224, 192, 240), (), home), 'pot': (3, (175, 240, 192, 257), (), home), 'crates': (3, (271, 95, 288, 128), (), home), 'logs': (3, (144, 495, 160, 528), (), home)}
DOOR = {'infirmary': 120, 'cottage': 408, 'kitchen': 232, 'shop': 200, 'inn': 358}      # the middle of each door's square, on its own map


def piece(n):
    m, box, rub, f = PIECES[n]; a = recolour(whole(m, box, rub), f)
    if n != 'fern': return a
    y, x = np.nonzero(a[..., 3]); q = a[y.min():y.max() + 1, x.min():x.max() + 1][:16, :16]; a = np.zeros((16, 16, 4), np.uint8); a[16 - q.shape[0]:, (16 - q.shape[1]) // 2:][:, :q.shape[1]] = q; return a      # one plant, one square


# ---------------------------------------------------------------- where everything is, in squares
LEDGE = T.bend(((-1, 12.6), (4, 13), (10, 14.4), (16, 15.2), (22, 14.8), (28, 13.2), (34, 12.6), (39, 13.6), (43, 15.2)))
STAIRS = 21,
WAYS = (((20.6, 41, 1.2), (21, 35, 1.1), (19.6, 30, 1.1), (21, 26, 1.5)), ((20.4, 25.6, 2.4), (22.6, 25.8, 2.4)), ((21.6, 24, 1.), (22.2, 20, .9), (22, 17, .9)), ((22, 14, .9), (18, 13.2, .8), (13.5, 12.6, .9)), ((22, 14, .9), (26, 11.8, .8), (30.4, 11.4, .9)),
        ((20, 26, 1.), (15, 27.2, .9), (9.5, 26, 1.)), ((23, 26, 1.), (28, 25.4, .8), (34.4, 25.2, 1.)), ((20.6, 31, 1.), (25, 34, .8), (31.4, 34.6, .9)), ((17.4, 25.6, .7), (16, 23.6, .6)), ((25, 25.4, .7), (27, 23.4, .6)))
HOUSES = {2: ('infirmary', 13, 12), 5: ('kitchen', 30, 11), 3: ('cottage', 9, 25), 4: ('shop', 34, 24), 6: ('inn', 31, 34)}      # exit: name, column of the door, the row before it
DOORS = {n: (q[1], q[2] - 1) for n, q in HOUSES.items()}
WEST, EAST = [(x, z) for z in (20, 22) for x in range(12, 18)], [(x, z) for z in (19, 21) for x in range(26, 31)]
WELL, BASKET = ((21, 26), (22, 26), (21, 25), (22, 25)), ((18, 22),)
THINGS = (('well', 22, 27), ('sack', 18.5, 23), ('crates', 27.5, 11), ('pot', 33.5, 10.8), ('logs', 8.5, 11.6), ('sack', 17.5, 11.6), ('logs', 5.5, 24.8), ('pot', 12.5, 24.8), ('sack', 38.5, 25.9), ('pot', 34.5, 33.8), ('logs', 24.5, 33.8),
          ('boulder', 3.4, 19.4), ('boulder_b', 38.2, 28.6), ('boulder', 12.4, 33.6), ('boulder_b', 25.4, 9.4))
LONE = (('oak', 6.4, 31.6), ('red', 24.4, 21.6), ('pine_d', 33.4, 18.6), ('oak_b', 37.2, 18.8), ('pine', 15.6, 32.4), ('pine_c', 25.6, 30.6), ('red', 4.6, 10.8), ('pine_d', 36.4, 11.2), ('pine_b', 20.4, 9.6), ('oak', 24.4, 7.8), ('pine_c', 6.4, 18.2))


def compose():
    t = T.Town(W, H, 23); X, Z = t.X, t.Z
    grass = shades(17, (304, 336, 320, 352), .40, .46, .30, (.93, .98, 1.02, 1.07)); lush = shades(17, (304, 336, 320, 352), .34, .42, .32, (.93, .98, 1.02, 1.07)); earth = T.D.texture('veilrest')
    t.fill(np.ones(X.shape, bool), grass); far = T.near(X, Z, WAYS)
    t.fill(t.soften((t.slow * .8 + t.quick * .7 > .95) & (far > 1.6) & (np.abs(Z - LEDGE(X) - .8) > 2.4)), lush)
    way = t.soften(far + t.slow * .12 + t.quick * .12 < 0); t.fill(way, earth); t.ways = way; t.edge(way, (112, 104, 64, 255), 1.5)
    for bed in (WEST, EAST):                                         # turned earth, a finger wider than what grows in it
        x0, x1, z0, z1 = min(x for x, _ in bed), max(x for x, _ in bed) + 1, min(z for _, z in bed), max(z for _, z in bed) + 1
        soil = t.soften((np.abs(X - (x0 + x1) / 2) < (x1 - x0) / 2 + .35) & (np.abs(Z - (z0 + z1) / 2) < (z1 - z0) / 2 + .35)); t.fill(soil, (earth * .62).astype(np.uint8) & 248); t.edge(soil, (56, 48, 32, 255), 1.5)
    t.cliff(LEDGE, strip())
    for x in STAIRS: t.stairs(steps(), x)
    for n, x, z in HOUSES.values(): a = piece(n); t.stand('house ' + n, a, x * 16 + 8, z * 16, middle=DOOR[n] - T.CORNER[0])
    for n, x, z in THINGS + LONE: t.stand(n, piece(n), x * 16, np.ceil(z) * 16, (n, x, z) in LONE or n == 'well')
    for x, z in WEST + EAST: t.stand('herb', piece('fern'), x * 16 + 8, z * 16 + 16, False)
    TOP = (('pine', 1, 2), ('pine_b', 3, 2), ('oak', 6, 2), ('pine_d', 0, 4), ('red', 2, 4), ('pine_c', 4, 4)); SIDE = (('pine_b', 0, 0), ('pine', 1, 1), ('red', 0, 2), ('pine_d', 0, 4), ('pine_c', 1, 5)); wood = []
    for k in range(-1, W // 8 + 1): wood += [(n, k * 8 + x, z) for n, x, z in TOP] + [(n, k * 8 + x, H - 3 + z) for n, x, z in TOP]
    for k in range(H // 6): wood += [(n, x, 7 + k * 6 + z) for n, x, z in SIDE] + [(n, W - 1 - x, 7 + k * 6 + z) for n, x, z in SIDE]
    for n, x, z in sorted(wood, key=lambda q: q[2]):
        a = piece(n); c = int(np.clip(x * 16 + 8, 0, W * 16 - 1)); up = t.top[c]
        if (z > 30 and abs(x + .5 - 20.6) < 3.6) or up - 2 < z * 16 < up + 44 or any(k.startswith('house') and abs(b + q.shape[1] / 2 - x * 16 - 8) < (q.shape[1] + a.shape[1]) / 2 - 4 and c < z * 16 and c + q.shape[0] > z * 16 - a.shape[0] for k, q, b, c, _ in t.stood): continue
        t.stand('wood', a, x * 16 + 8, z * 16, False)
    rng = np.random.default_rng(9); way16 = way.reshape(H, 16, W, 16).any((1, 3))
    for i in range(90):                                              # wild herbs in the grass: walked through
        a = piece('fern'); x, z = int(rng.integers(2, W - 3)), int(rng.integers(4, H - 2)); q = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + a.shape[1]]
        if len(t.soft) < 26 and t.free(x * 16 + 8, z * 16 + 16, a) and not t.wall[q].any() and not t.steps[z, x] and not way16[z, x] and not (11 <= x <= 18 and 19 <= z <= 23 or 25 <= x <= 31 and 18 <= z <= 22) and all(np.hypot(x * 16 - b, z * 16 + 16 - a.shape[0] - c) > 40 for _, b, c in t.soft): t.soft.append((a, x * 16, z * 16 + 16 - a.shape[0]))
    for a, x, y in t.soft: T.over(t.low, a, x, y)
    wrong = t.lay(); return t, wrong


EVENTS = {50: WELL, 51: WEST, 52: EAST, 53: BASKET}
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    t, wrong = compose(); t.settle(DOORS, {1: [(x, H - 1) for x in range(18, 24)]}, EVENTS, (20, H - 2)); print('doors', DOORS)
    if a.png: t.picture(a.png)
    print('tiles wanted', t.count())
    if a.write:
        assert not wrong and not t.lost
        t.write('map_editor_veilrestexterior', 'Field_EditorVeilrestExterior', 'Our own refuge, from pieces of The Broken Seal: tools/ashfall_devkit/map_factory/veilrest.py', DOORS, thick=[c for v in EVENTS.values() for c in v], png=a.png, art='Tileset_EditorVeilrestExterior')
