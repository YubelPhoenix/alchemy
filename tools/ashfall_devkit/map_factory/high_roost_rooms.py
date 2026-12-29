#!/usr/bin/env python3
"""The seven huts of High-Roost: round rooms woven of sticks, on one map, from the huts of the Lost Age's map 106, the summer gone out of their colours.
Doors 2 to 8, as on high_roost.py.    high_roost_rooms.py [--png OUT.png] [--write]"""
import argparse
import colorsys
import bleakwatch_rooms as R
from port_veylan import tint
from tla_rooms import Room

N = 106


def dry(row, k, c):
    """Old sticks and dry reeds: the yellow greyed, the green leaves brown, blue cloth and the lamps' own light left"""
    if row in (12, 13): return [int(v) for v in c]
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if .2 < h < .48: return tint(c, .13, .56, .34)                   # leaves and green jars
    if h >= .48 and h < .8: return tint(c, .62, .66, .42)
    return tint(c, .085 if h > .06 else .05, .60 if l < .75 else .68, .40)


def hut(n, box, door, at, who, clear=(), put=(), read=None, flip=False, other=None):
    def make():
        p = Room(N, *box, dry)
        for q in clear: p.clear(*q)
        for q in put: p.put(*q)
        p.door(n, door)
        if flip: p.flip()
        p.read = read or {}; p.at, p.who, p.other = at, who, other
        return p
    return make


A, C, D_, E, G, K = (2, 1, 11, 10), (37, 1, 11, 10), (2, 16, 11, 10), (20, 16, 11, 10), (2, 32, 11, 10), (2, 48, 11, 10)
ROOMS = {
    'counting': (hut(2, E, (25, 25), (25, 24), (23, 20), read={40: [(23, 22), (24, 22)]}), 0, 0),
    'bought': (hut(3, A, (7, 10), (7, 9), (8, 5), read={41: [(5, 4), (6, 4), (5, 5)]}), 12, 0),
    'sold': (hut(4, C, (42, 10), (42, 9), (40, 6)), 24, 0),
    'birds': (hut(5, D_, (7, 25), (7, 24), (8, 20)), 0, 12),
    'empty': (hut(6, C, (42, 10), (42, 9), (44, 6), read={42: [(40, 4)], 43: [(43, 5), (44, 5), (43, 6), (44, 6)]}, flip=True), 12, 12),
    'ring': (hut(7, K, (7, 57), (7, 56), (8, 51), read={}), 24, 12),
    'watch': (hut(8, G, (7, 41), (7, 40), (9, 36)), 0, 24)}
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args()
    p, spots = R.build(N, ROOMS, dry, (36, 36)); print(spots)
    if args.png: R.picture(p, args.png)
    if args.write:
        from tla_import import MAPS
        (MAPS / 'fab_high_roost_huts').mkdir(exist_ok=True)
        print(p.write('fab_high_roost_huts', 'Field_FabHighRoostHuts', 'Our own huts from Lost Age pieces: tools/ashfall_devkit/map_factory/high_roost_rooms.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
