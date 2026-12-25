#!/usr/bin/env python3
"""Mournhollow, where nobody lives: a village in a hollow under a bent ledge, its houses shut, its bell still hung.

Built by town_forge.py from whole pieces of The Broken Seal: thatched houses, tower and rock of Vault, a house and a shop of Vale, steps of Bilibin.
The story needs (gaol.c): records house in the west, small cottage north of the memorial, large home south-east of it, provisioner in the
north-east, an east home, the memorial, and the empty freight boxes.     mournhollow.py --png OUT.png [--write]"""
import argparse
import numpy as np
from scipy.ndimage import gaussian_filter
import town_forge as T
from town_forge import whole, recolour, view, shades

W, H = 46, 42
T.D.TEXTURE['mournhollow'] = 91, (33, 35), .095, .365, .15
T.bare(17, ((4, 100, 14, 140), (200, 130, 226, 150), (300, 330, 330, 345), (150, 70, 176, 78), (222, 70, 250, 78), (314, 100, 372, 110), (346, 296, 356, 330)))
T.bare(3, ((300, 100, 312, 160), (290, 215, 298, 240), (200, 185, 230, 200), (296, 200, 302, 230), (256, 480, 262, 530), (150, 520, 156, 540)))


# ---------------------------------------------------------------- the light: overcast, and nobody has mended anything
def home(h, l, s):
    if .17 < h < .6 and s > .3 and l < .8: return (.24, l * .42, .16)
    if .55 <= h < .75: return (.62, l * .45, .18)                    # panes
    if l > .8: return (.11, .50 * l, .06)                            # plaster and chimneys
    return (.085, l * .74, min(s, .55) * .40) if h < .12 else (.105, l * .70, min(s, .6) * .32)


def leaf(h, l, s):
    if h < .1 or h > .85: return (.05, l * .52, .24) if l > .22 else (.07, l * .7, .2)
    return (.10 if h < .19 else .22 if h < .4 else .30, l * .50, .17)


def rock(h, l, s):
    if .17 < h < .5 and s > .35: return None
    return (.09, l * .76, min(s, .5) * .30)


def cold(h, l, s): return (.60, l * .72, .08)


def strip():
    """Vault's rock wall, six columns of it that repeat, with the lip of grass left off"""
    a = view(17)[476:511, 80:176].copy(); return recolour(a, rock)


def steps():
    a = view(31)[22:70, 208:240].copy(); return recolour(a, lambda h, l, s: (.08, l * .78, min(s, .5) * .36))


PIECES = {                                                           # map, box in pixels, what to clear of its neighbours, colours
    'large': (17, (64, 10, 196, 130), ((0, 0, 15, 130), (68, 0, 100, 18), (112, 84, 132, 110)), home), 'cottage': (17, (358, 246, 442, 338), ((0, 64, 12, 92),), home),
    'tall': (17, (268, 206, 340, 322), ((0, 50, 4, 116), (68, 40, 72, 116)), home), 'records': (3, (190, 160, 297, 274), ((0, 60, 3, 114),), home), 'shop': (3, (150, 456, 266, 545), ((55, 0, 116, 10), (0, 38, 5, 90)), home),
    'bell': (17, (252, 12, 308, 146), ((0, 0, 4, 134), (53, 100, 56, 134)), home), 'well': (17, (110, 382, 146, 416), (), cold), 'boulder': (17, (352, 114, 386, 144), (), rock), 'boulder_b': (17, (206, 474, 242, 506), (), rock),
    'pine': (17, (6, 56, 42, 113), (), leaf), 'pine_b': (17, (54, 200, 90, 254), (), leaf), 'pine_c': (17, (120, 312, 154, 365), (), leaf), 'pine_d': (17, (312, 360, 344, 411), (), leaf),
    'oak': (17, (183, 6, 250, 78), (), leaf), 'oak_b': (17, (248, 438, 314, 510), (), leaf), 'fern': (17, (38, 480, 57, 497), (), leaf), 'cellar': (17, (39, 254, 84, 289), (), home)}
DOOR = {'large': 120, 'cottage': 408, 'tall': 312, 'records': 232, 'shop': 200}      # the middle of each door's square, on its own map
OURS = 'old_mournhollow.png'                                         # what the first Mournhollow already had: bare trees, graves, the memorial
OLD = {'bare': (0, 36, 33, 81), 'bare_b': (319, 17, 352, 65), 'bare_c': (478, 36, 512, 81), 'bare_d': (160, 276, 192, 321), 'memorial': (176, 193, 207, 224), 'grave': (50, 244, 63, 257), 'grave_b': (81, 243, 95, 257), 'grave_c': (49, 274, 63, 289),
       'box': (337, 145, 352, 161), 'sack': (127, 127, 145, 145), 'pot': (367, 319, 385, 337), 'tuft': (0, 20, 16, 32), 'tuft_b': (208, 131, 225, 145), 'stones': (32, 308, 49, 320), 'logs': (352, 255, 369, 273)}


def piece(n, flip=False):
    if n in OLD:
        x0, y0, x1, y1 = OLD[n]; a = T.on_squares(view(OURS)[y0:y1, x0:x1].copy(), x0, y0)
        a = recolour(a, lambda h, l, s: (.08, min(.8, l * 1.12), min(.3, s * .8)) if h < .16 or h > .85 else (.20, l * 1.15, .12) if 'tuft' in n else (.13, l * 1.12, .05))
    else: m, box, rub, f = PIECES[n]; a = recolour(whole(m, box, rub, through=n == 'bell'), f)
    return a[:, ::-1].copy() if flip else a


# ---------------------------------------------------------------- where everything is, in squares
LEDGE = T.bend(((-1, 17), (4, 16), (10, 13.6), (17, 12.4), (24, 12.3), (31, 13.2), (36, 13.6), (41, 15.4), (47, 17.8)))
STAIRS = 26, 12
GREEN = 22.5, 21.6
WAYS = (((22, 43, 1.2), (22.6, 37, 1.1), (20.6, 31, 1.1), (22.2, 25, 1.4)), ((22.4, 21.8, 2.6), (22.8, 22, 2.6)), ((21, 23.5, 1.), (15.5, 25.2, .9), (10, 24.4, 1.)), ((24, 20.5, 1.), (26.6, 18, .9), (27, 15, .9)), ((27, 11.6, .9), (24.5, 10.4, .8), (19.6, 10.4, .8)),
        ((27, 11.6, .9), (31, 11.4, .8), (35.4, 11.4, .8)), ((25, 22.6, .9), (31, 21.8, .8), (36, 23.4, .8), (41.5, 24.4, .8)), ((22.6, 27, 1.), (27, 31.4, .9), (32.5, 32.4, 1.)), ((14.6, 24.6, .8), (13.2, 20, .7), (13, 16, .8)), ((13, 12, .8), (9.5, 12.9, .6), (6.4, 13.4, .6)),
        ((20.6, 31, .8), (15.5, 32.2, .7), (11, 33.2, .7), (8.4, 33.4, .5)))
HOUSES = {3: ('cottage', 20, 9), 5: ('shop', 34, 10), 2: ('records', 10, 23, True), 4: ('large', 31, 31), 6: ('tall', 41, 23)}      # exit: name, column of the door, the row before it[, turned round]
DOORS = {n: (q[1], q[2] - 1) for n, q in HOUSES.items()}
MEMORIAL, FREIGHT = ((22, 21), (23, 21)), ((27, 36), (28, 36), (28, 35))
THINGS = (('bell', 6.2, 12.4), ('well', 16.5, 29), ('memorial', 22.5, 22)) + tuple(('box', x + .5, z + .95) for x, z in FREIGHT) + (('sack', 29.5, 37), ('cellar', 19.6, 14.62), ('pot', 30.4, 9.8), ('box', 30.0, 8.7), ('logs', 23.6, 9), ('sack', 13.5, 22.9), ('logs', 36.6, 30.8), ('pot', 27.5, 30.5),
          ('grave', 7.5, 32), ('grave_b', 9.5, 32), ('grave_c', 11.5, 31), ('grave_b', 6.5, 36), ('grave', 8.5, 36), ('grave_c', 10.5, 36), ('grave', 12.5, 36), ('stones', 13.5, 31), ('boulder', 2.6, 27.4), ('boulder_b', 41.4, 29.4), ('boulder', 16.6, 37.6), ('boulder_b', 40.4, 12.6), ('stones', 18.3, 34.6), ('stones', 31.6, 16.7), ('stones', 21.5, 22))
LONE = (('bare', 17.4, 20.8), ('bare_c', 27.6, 26.4), ('bare_b', 5.2, 30.6), ('oak', 36.6, 20.2), ('bare_d', 4.9, 34.9), ('bare', 30.0, 20.0), ('oak_b', 38.8, 36.4), ('bare_c', 11.0, 9.4), ('pine', 14.2, 10.6), ('pine_d', 28.4, 7.2), ('pine_b', 25.9, 7.4), ('bare_b', 33.6, 35.6), ('pine_c', 19.2, 26.6), ('pine_d', 38.4, 27.2), ('pine', 34.0, 19.2))


def compose():
    t = T.Town(W, H, 17); X, Z = t.X, t.Z
    grass = shades(17, (304, 336, 320, 352), .23, .285, .15); dry = shades(17, (304, 336, 320, 352), .155, .335, .17); earth = T.D.texture('mournhollow')
    t.fill(np.ones(X.shape, bool), grass)
    far = T.near(X, Z, WAYS); t.fill(t.soften((t.slow * .8 + t.quick * .7 > .95) & (far > 1.6) & (np.abs(Z - LEDGE(X) - .8) > 2.4)), dry)
    way = t.soften((far + t.slow * .2 + t.quick * .2 < 0) & (t.quick * .8 + t.slow * .5 > -1.8))      # grass has come up through it
    t.fill(way, earth); t.ways = way; t.edge(way, (72, 64, 48, 255), 1.5)
    t.cliff(LEDGE, strip())
    for x in STAIRS: t.stairs(steps(), x)
    for n, x, z, *f in HOUSES.values():
        a = piece(n); d = DOOR[n] - T.CORNER[0]; t.stand('house ' + n, a[:, ::-1].copy() if f else a, x * 16 + 8, z * 16, middle=a.shape[1] - d if f else d)
    for n, x, z in THINGS + LONE:
        if n == 'stones': a = piece(n); t.soft.append((a, round((x * 16 - a.shape[1] / 2) / 16) * 16, round((np.ceil(z) * 16 - a.shape[0]) / 16) * 16)); continue      # flat in the grass: walked over
        t.stand(n, piece(n), x * 16, np.ceil(z) * 16, (n, x, z) in LONE or n in ('bell', 'well'))
    # the wood round it, one stand of trees set again and again as the game does it
    TOP = (('pine', 1, 2), ('pine_b', 3, 2), ('oak', 6, 2), ('pine_d', 0, 4), ('bare', 2, 4), ('pine_c', 4, 4)); SIDE = (('pine_b', 0, 0), ('pine', 1, 1), ('bare_c', 0, 2), ('pine_d', 0, 4), ('pine_c', 1, 5)); wood = []
    for k in range(-1, W // 8 + 1):
        wood += [(n, k * 8 + x, z) for n, x, z in TOP] + [(n, k * 8 + x, H - 3 + z) for n, x, z in TOP]
    for k in range(H // 6):
        wood += [(n, x, 7 + k * 6 + z) for n, x, z in SIDE] + [(n, W - 1 - x, 7 + k * 6 + z) for n, x, z in SIDE]
    wood += [('pine', 0, 16), ('pine_b', W - 1, 16)]
    for n, x, z in sorted(wood, key=lambda q: q[2]):
        a = piece(n); c = int(np.clip(x * 16 + 8, 0, W * 16 - 1)); up = t.top[c]
        if (z > 30 and abs(x + .5 - 22) < 5.6) or up - 2 < z * 16 < up + 44 or any(k.startswith('house') and abs(b + q.shape[1] / 2 - x * 16 - 8) < (q.shape[1] + a.shape[1]) / 2 - 4 and c < z * 16 and c + q.shape[0] > z * 16 - a.shape[0] for k, q, b, c, _ in t.stood): continue
        t.stand('wood', a, x * 16 + 8, z * 16, False)      # their shade would cost more tiles than all the houses
    # weeds, thickest where people no longer walk
    rng = np.random.default_rng(5); way16 = way.reshape(H, 16, W, 16).any((1, 3)); full = {(x, z) for x, z in FREIGHT}
    for i in range(130):
        n = ('tuft', 'tuft_b', 'fern', 'tuft', 'tuft_b')[rng.integers(5)]; a = piece(n); x, z = int(rng.integers(2, W - 3)), int(rng.integers(4, H - 2)); q = np.s_[z * 16:z * 16 + 16, x * 16:x * 16 + a.shape[1]]
        if t.free(x * 16 + a.shape[1] // 2, z * 16 + 16, a) and not t.wall[q].any() and not t.steps[z, x] and not way16[z, x]: t.soft.append((a, x * 16, z * 16 + 16 - a.shape[0]))
    for a, x, y in t.soft: T.over(t.low, a, x, y)
    wrong = t.lay(); return t, wrong


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    t, wrong = compose(); t.settle(DOORS, {1: [(x, H - 1) for x in range(15, 28)]}, {50: MEMORIAL, 51: FREIGHT[::2]}, (22, H - 2)); print('doors', DOORS)
    if a.png: t.picture(a.png)
    print('tiles wanted', t.count())
    if a.write:
        assert not wrong and not t.lost
        t.write('map_editor_mournhollow', 'Field_EditorMournhollow', 'Our own empty village, from pieces of The Broken Seal: tools/ashfall_devkit/map_factory/mournhollow.py', DOORS, thick=(*MEMORIAL, *FREIGHT[::2]), png=a.png, art='Tileset_EditorMournhollow')
