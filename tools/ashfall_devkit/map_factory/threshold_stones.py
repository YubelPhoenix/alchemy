#!/usr/bin/env python3
"""The Silent Threshold itself: a spit of sand the ebb uncovers, and the stones standing round the end of it.

Painted as Mirehaven is (mirehaven.py: the Lost Age's own sand and shallows, pixel by pixel, over its sea); the stones are the
Lost Age's pillars of rock (map 279), whole. The way on, to the other side, runs out under the water in the north.
"""
import argparse
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
import mirehaven as M
from tla_pieces import Canvas, Source, pack

W, H = 40, 42
M.W, M.H = W, H
M.LOOK.update({M.MUD: ((4, 20), .70, .44, .09), M.DARK: ((4, 20), .70, .33, .13), M.SHALLOW: ((28, 25), .72, .40, .28)})
M.BLENDS = 1
# from the cave's mouth in the south, over the flat the stones stand round, and on to where the lamp comes from
SPIT = (((19.5, 44, 1.5), (19.2, 38, 1.7), (17.6, 33.5, 1.6), (19.4, 28, 2.2), (19.8, 23.5, 5.2), (19.8, 20, 6.4), (19.6, 16, 4.6), (20.4, 11, 1.8), (21.2, 7, 1.4), (20.6, 3.6, .9)),
        ((26.5, 27.5, .9), (28, 30, 1.2)), ((9.8, 22, .6), (8.4, 24.4, 1.1)), ((30, 12.4, 1.), (31, 11, .6)))
S = 279
BIG, TALL, LOW, STUMP = ((S, (0, 35, 4, 41), (38, 611), (), None), (S, (3, 36, 7, 41), (72, 615), ((0, 0, 50, 4096),), None),
                         (S, (6, 37, 10, 41), (113, 618), (), None), (S, (9, 37, 12, 41), (178, 619), (), None))
THINGS = ((BIG, 11, 9), (BIG, 25, 9), (TALL, 8, 16), (TALL, 28, 17), (BIG, 28, 22), (BIG, 7, 21), (TALL, 11, 26), (LOW, 25, 27),              # the ring
          (LOW, 15, 7), (LOW, 3, 13), (STUMP, 33, 14), (TALL, 33, 5), (LOW, 5, 32), (STUMP, 14, 34), (STUMP, 24, 35), (TALL, 31, 32), (LOW, 1, 3), (STUMP, 34, 27), (STUMP, 2, 25), (BIG, 8, 0), (LOW, 35, 37))
EVENTS = {1: [(x, 41) for x in range(18, 22)]}


def plan():
    Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32
    n = np.random.default_rng(9)
    noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q))
    slow, quick, fine = noise(24), noise(8), noise(2.2)
    d = M.ways(X, Z, SPIT) + slow * .5 + quick * .28 + fine * .07       # below nothing: dry
    k = np.full(X.shape, M.DEEP)
    k[d < 2.2 + quick * .4] = M.SHALLOW
    k[d < 0] = M.DARK                                                   # wet still
    k[d + slow * .35 + quick * .3 < -1.5] = M.MUD
    edge = distance_transform_edt(k >= M.FOAM)
    k[(edge < 1.6 + (fine > .2)) & (k == M.SHALLOW) & (quick > -1.1)] = M.FOAM
    # the moon on the water
    path = np.abs(X - 33.5 - .5 * np.sin(Z * 1.3)) < .5 + Z * .035 + quick * .3
    k[(k == M.DEEP) & path & (np.sin(Z * 9.5 + slow * 2.4) > .55) & (fine > -.6)] = M.FOAM
    return k, d


def stones():
    sources = {n: Source(n) for n in (144, 129, S, 91)}
    c = Canvas(W, H)
    M.MIXED.clear()
    k, _ = plan()
    M.ground(c, sources[144], k)
    old = M.mire
    def look(key, i, v):                                                # the stones: grey, and pale with salt at the top
        return M.tint(v, .70, .66, .16) if key[0] == S and .02 < __import__('colorsys').rgb_to_hls(*(int(q) / 255 for q in v))[0] < .2 else M.tint(v, .72, .7, .4) if key[0] == S else old(key, i, v)
    M.mire = look
    for thing, x, z in THINGS:
        M.set_down(c, sources, thing, x, z)
    M.PIER = []
    M.EVENTS = EVENTS
    M.blocked(c, k)
    for n, squares in EVENTS.items():
        for x, z in squares:
            c.event[z, x] = n if k[z * 16 + 8, x * 16 + 8] < M.FOAM else 255
    M.sink(c, sources)
    M.settle(c)
    return sources, c


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    sources, c = stones()
    if args.png:
        M.picture(c, sources, args.png)
    if args.write:
        print(pack(c, 'fab_threshold_stones', 'Field_FabThresholdStones', 'Our own shore, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/threshold_stones.py',
                   (M.Ink, M.Blend, *sources.values()), sea=(sources[91], 2), recolour=M.mire, anims='games/tbs/src/map/fab_port_veylan/tileset_anims.script.lz', split=True))
