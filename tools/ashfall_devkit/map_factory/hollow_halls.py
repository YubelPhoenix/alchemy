#!/usr/bin/env python3
"""Hollow Crown, where Varethia buried its kings, in the palace stone of the Lost Age (map 191). Upper floor: a long nave whose roof and floor have come down in the middle, the stonecarver's shop under it,
and the chapel with the royal crest. Lower floor: the old throne on its dais, with black water risen on both sides of the carpet and the tombs standing in it. People, tombs with letters and the
crest stand where the scripts want them. `hollow_halls.py 1|2 [--png OUT.png] [--draft [--open]] [--write]`"""
import sys
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import old_hall as O
import stone_halls as S
from cinderpost import ROCK, art, recolour, over

W, H = 48, 40


def dusk(h, l, s):
    """the palace's lavender as cold grey, its deep blue lines as violet shade"""
    return (.71, min(.80, l * .80), .16) if l > .06 else (0, 0, 0)


def slate(h, l, s): return (.68, l * .44, .18)
def wine(h, l, s): return (.965, l * .62, .62)
def bone(h, l, s): return (.72, min(.84, l * .92 + .04), .10)
def black(h, l, s): return (.68, l * .50, .42)
def tomb_(h, l, s): return (.72, l * .92, .08)


def step(h, x, z, n, w): 
    for j in range(n): h.put(x, z + j, O.steps(lambda a, l, s: (.71, l * .66, .14), w))


def niche(h, x, z):
    q = recolour(art(191, (9, 23, 12, 25), S.ALL), dusk); h.put(x, z, q)


def moon(h, cx, cz, r, seed=5):
    """light from a hole in the roof: the great moon's, pale, in two steps"""
    n = gaussian_filter(np.random.default_rng(seed).standard_normal((H * 16, W * 16)), 9); n /= n.std(); Z, X = np.mgrid[:H * 16, :W * 16] / 16; d = np.hypot((X - cx), (Z - cz) * 1.35) + n * .28; f = np.kron(h.ev != 255, np.ones((16, 16), bool)) | np.kron(h.f, np.ones((16, 16), bool))
    for q, k in ((r, 1.32), (r * .62, 1.24)): m = f & (d < q); h.low[m, :3] = np.clip(h.low[m, :3] * np.array([k, k, k * 1.06]), 0, 248).astype(np.uint8) & 248


def rubble(h, *at):
    for k_, x, z in at:
        q = art(213, (*ROCK[k_], ROCK[k_][0] + 1, ROCK[k_][1] + 1), (0, 1)); r, g, b = (q[..., i].astype(int) for i in range(3)); q = q.copy(); q[~(r > b + 24)] = 0; q = recolour(q, lambda a, l, s: (.71, min(.8, l * 1.02 + .02), .12))
        if h.ev[z, x] == 0: h.stand(x, z, q)
        else: h.flat(x, z, q)


def weeds(h, *at):
    """what grows where light falls in: the violet grass of Nereth"""
    a = art(209, (11, 17, 13, 19), S.ALL); r, g, b = (a[..., i].astype(int) for i in range(3)); a = a.copy(); a[~((g > r + 10) | (np.minimum(np.minimum(r, g), b) > 225))] = 0; a = S.D.lone(a); y, x = np.nonzero(a[..., 3]); a = recolour(a[y.min():y.max() + 1, x.min():x.max() + 1], lambda h_, l, s: (.76, min(.8, l * .9), .42) if s > .2 and l < .8 else (.72, .82, .3))
    for x, z in at: h.flat(x + .15, z + .3, a)


def things(h, urns=(), lamps=(), flowers=(), tombs=(), names={}):
    urn, lamp, fl, tomb = recolour(S.palace(*S.URN), bone), S.palace(*S.LAMP), S.palace(*S.FLOWERS), recolour(S.palace(*S.TOMB), tomb_)
    for x, z in tombs: h.stand(x, z + 2, tomb, 2, 3, names.get((x, z), 255))
    for x, z in urns: h.stand(x, z, urn)
    for x, z in flowers: h.stand(x, z, fl)
    for x, z in lamps: h.flat(x, z, lamp)


def pillars(h, *at):
    for x, z, broken in at: q = O.column(lambda a, l, s: (.72, min(.82, l * .88), .12), broken); h.stand(x, z, q, 1)


def upper(open_):
    S.D.W, S.D.H = W, H; p = S.Plan(W, H); p(36, 39, 32, 39); p(33, 43, 23, 31); p(31, 45, 25, 30); p(37, 38, 18, 23); p(16, 45, 9, 17); p(3, 12, 8, 16); p(12, 17, 11, 17); p(4, 11, 7, 8); p(14, 15, 18, 21); p(11, 27, 22, 29); p(27, 31, 26, 27)
    h = S.Hall('palace', p.rows(), dusk, ground=slate).lay();
    n = gaussian_filter(np.random.default_rng(3).standard_normal((H * 16, W * 16)), 8); n /= n.std(); n2 = gaussian_filter(np.random.default_rng(4).standard_normal((H * 16, W * 16)), 2); n2 /= n2.std(); Z, X = np.mgrid[:H * 16, :W * 16] / 16; gone = np.hypot((X - 28.7) / 4.3, (Z - 13.1) / 2.1) + n * .10 + n2 * .02 < 1; gone = __import__("scipy.ndimage").ndimage.binary_opening(gone, iterations=6)
    step(h, 37, 18, 5, 2); step(h, 14, 18, 4, 2)
    h.rug(6, 11, 23, 12, wine); h.rug(34, 11, 43, 12, wine); h.rug(6, 7, 8, 12, wine); h.rug(36, 25, 39, 35, wine)
    for x in (18, 23, 33, 40): niche(h, x, 7)
    S.hole(h, gone, lambda a, l, s_: (.71, min(.8, l * 1.1), .14)); named = {(19, 22): 50, (22, 22): 51, (3, 9): 52, (10, 9): 53, (21, 9): 54, (43, 9): 55}
    things(h, tombs=((19, 22), (22, 22), (3, 9), (10, 9), (21, 9), (43, 9), (36, 9), (33, 23), (42, 23), (16, 9)), names=named, urns=((26, 16), (35, 15), (31, 30), (45, 30), (5, 16), (24, 29), (3, 14)), flowers=((5, 10), (9, 10), (41, 26), (35, 24), (39, 10), (25, 28)), lamps=((4.4, 4.4), (9, 4.4), (15.4, 19.4), (26, 19.4), (35, 20.4), (40, 20.4), (37, 6.4), (27.6, 6.4)))
    pillars(h, (19, 16, 0), (23, 16, 22), (33, 16, 40), (40, 16, 0), (43, 16, 0), (35, 30, 0), (40, 30, 0))
    bench, stool, bar, wood = (S.palace(*t) for t in (S.TABLE, S.STOOL, S.BARREL, S.WOOD)); h.stand(12, 23, bench, 3, 2); h.stand(16, 24, stool); h.stand(12, 28, bar); h.stand(13, 28, wood)
    block = recolour(S.palace(*S.TOMB), lambda a, l, s: (.10, min(.86, .52 + l * .28), .06))[24:]; h.stand(25, 25, block, 2, 2); h.stand(16, 28, block, 2, 2); h.stand(19, 28, block, 2, 2)      # stones he has not cut yet
    rubble(h, ('stack', 24, 13), ('one', 26, 9), ('two', 32, 11), ('one', 31, 16), ('stack', 29, 16), ('two', 27, 17), ('one', 33, 12), ('one', 24, 10), ('two', 30, 9), ('one', 35, 17), ('stack', 20, 25), ('one', 24, 23), ('one', 18, 25))
    moon(h, 28.6, 12.6, 6.6); weeds(h, (25, 15), (28, 15), (32, 9), (26, 16), (33, 13), (30, 17), (24, 15), (31, 8.6), (23, 12), (34, 10))
    h.ev[39] = 255
    if open_: h.low[6 * 16 - 26:7 * 16, 7 * 16 - 4:8 * 16 + 4, :3] = (8, 4, 16); a = S.palace(9, 55, 3, 3, (0, 1), dusk); h.put(6, 4, a); h.ev[6, 7] = 2
    else: h.put(7, 4, S.palace(12, 1, 2, 3, (0,), dusk))
    return h


def lower(open_):
    S.D.W, S.D.H = W, H; p = S.Plan(W, H); p(16, 21, 34, 39); p(4, 35, 26, 34); p(12, 25, 25, 26); p(9, 10, 14, 25); p(8, 28, 12, 13); p(20, 20, 10, 11); p(27, 40, 8, 14); p(29, 38, 7, 15); p(33, 34, 16, 25); p(11, 32, 19, 20); p(17, 26, 17, 21); p(20, 20, 13, 13, ' ')
    p(6, 14, 28, 32, 'w'); p(23, 33, 28, 32, 'w'); p(5, 14, 29, 31, 'w'); p(23, 34, 29, 31, 'w'); p(36, 38, 12, 14, 'w'); p(29, 31, 12, 14, 'w')
    h = S.Hall('palace', p.rows(), dusk, ground=slate).lay(); S.water(h, 'w', black, side=.86)
    h.rug(18, 28, 19, 38, wine); h.rug(33, 10, 35, 14, wine)
    throne = recolour(S.palace(*S.THRONE), lambda a, l, s: (.12, l * .92, .5) if a < .2 else (.95, l * .5, .5)); dais = np.zeros((40, 96, 4), np.uint8); dais[...] = (*[88, 80, 104], 255); dais[:3] = (136, 128, 152, 255); dais[24:] = recolour(art(191, (14, 24, 15, 25), S.ALL), dusk)[8:9, 8:9]
    step(h, 17, 27, 1, 4); h.stand(18, 26, throne, 2, 2); h.solid(18, 25, 2, 2, 61); h.ev[35, 16:22] = 60
    named = {(24, 17): 52, (17, 17): 53}
    tomb = recolour(S.palace(*S.TOMB), tomb_)
    for x, z in ((7, 28), (11, 30), (24, 30), (28, 28), (31, 30), (7, 31)):      # they stand in it to the knees
        q = tomb.copy(); q[-9:] = 0; h.stuff.append((z + 1, x, z - 1, q, False)); y = (z + 2) * 16 - 10; h.low[y:y + 2, x * 16 + 1:x * 16 + 31, :3] = (104, 96, 160)
    things(h, tombs=((24, 17), (17, 17), (28, 8), (38, 8)), names=named, urns=((4, 34), (35, 34), (12, 25), (25, 25), (28, 13), (39, 13), (26, 21)), flowers=((15, 28), (22, 28), (32, 9), (36, 9), (15, 31), (22, 31)), lamps=((15, 22.4), (21, 22.4), (28, 23.4), (6, 23.4), (13, 9.4), (25, 9.4), (31, 4.6), (36, 4.6), (21, 14.6)))
    pillars(h, (15, 34, 0), (21, 34, 0), (12, 34, 26), (25, 34, 0)); rubble(h, ('one', 9, 34), ('stack', 30, 34), ('one', 31, 33), ('two', 24, 12), ('one', 10, 17), ('one', 33, 22), ('stack', 14, 26), ('one', 29, 26))
    moon(h, 34.4, 11, 4.6); h.ev[39, 16:22] = 1; return h


if __name__ == '__main__':
    n = sys.argv.pop(1)
    if n == '1': S.main(upper, 'fab_hollow_crown_f1', 'Field_FabHollowCrownF1', __doc__, 1430, {'HollowCrown_OpenArch': ('a', (5, 3, 5, 5))}, 'hollow_crown_gate.inc', (37, 37))
    else: S.main(lower, 'fab_hollow_crown_f2', 'Field_FabHollowCrownF2', __doc__, 1430, None, None, (18, 37))
