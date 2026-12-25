#!/usr/bin/env python3
"""The six houses of the Last Quays from inside: map 10 of the Lost Age, the very rooms of the houses whose roofs the town is built with. Doors 2 to 7 as outside.
    quays_rooms.py [--png OUT.png] [--write]"""
import argparse
import colorsys
import bleakwatch_rooms as R
from port_veylan import tint
from tla_rooms import Room

BOWL, BASKET, WOOD, BENCH, CANDLE = (29, 22, 1, 1), (15, 30, 1, 1), (5, 25, 1, 2), (8, 7, 2, 2), (29, 27, 1, 2)


def damp(row, k, c):
    """Wet boards and tarred canvas: the yellow stone goes to brown wood, the bright mats fade, and only lamps keep their colour."""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if row == 13:
        return [int(v) for v in c]
    if .5 <= h < .85:
        return tint(c, .60, .62, .38)                   # the blankets, sailcloth blue
    if .17 < h < .5:
        return tint(c, .38, .50, .26)                   # the green mats
    if h < .05 or h > .9:
        return tint(c, .02, .62, .44)
    return tint(c, .080 if l < .62 else .095, .56 if l < .7 else .62, .44)


def room(x, z, w, h, door, squares, at, who, read=None, change=None, flip=False):
    def make():
        p = Room(10, x, z, w, h, damp)
        if change:
            change(p)
        p.door(door, *squares)
        if flip:
            p.flip()
        p.read, p.at, p.who, p.other = read or {}, at, who, None
        return p
    return make


def hall(p):
    """Cassian's: the two beds are gone, and the bowl stands where everyone could see it."""
    p.put(*BOWL, 10, 26); p.put(*CANDLE, 14, 24)


def inn(p): p.put(*WOOD, 28, 32)


ROOMS = {'hall': (room(2, 19, 16, 16, 2, ((10, 34), (11, 34)), (10, 32), (10, 24), {40: [(10, 26)]}, hall), 0, 0),
         'inn': (room(22, 19, 17, 16, 3, ((34, 31), (35, 31)), (34, 29), (33, 28), None, inn), 24, 0),
         'shop': (room(2, 40, 14, 10, 4, ((6, 49), (7, 49)), (6, 47), (12, 44)), 49, 0),
         'west': (room(2, 1, 12, 10, 5, ((9, 10), (10, 10)), (9, 8), (6, 5)), 0, 23),
         'south': (room(17, 1, 10, 13, 6, ((22, 13), (23, 13)), (22, 11), (22, 9)), 20, 23),
         'east': (room(31, 1, 14, 13, 7, ((39, 13), (40, 13)), (39, 11), (38, 8)), 38, 23)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args()
    p, spots = R.build(10, ROOMS, damp, (64, 37))      # far enough apart that no room shows the edge of the next; print(spots)
    if args.png:
        R.picture(p, args.png)
    if args.write:
        from tla_import import MAPS, TLA
        (MAPS / 'fab_quays_rooms').mkdir(exist_ok=True)
        print(p.write('fab_quays_rooms', 'Field_FabQuaysRooms', 'Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/quays_rooms.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                      anims='games/tbs/src/map/fab_quays_rooms/tileset_anims.script.lz'))
        (MAPS / 'fab_quays_rooms/tileset_anims.tsv').write_text((TLA / 'map/map_010/animation.tsv').read_text())
