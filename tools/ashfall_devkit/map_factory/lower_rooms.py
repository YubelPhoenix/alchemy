#!/usr/bin/env python3
"""Five houses of the Lower Quays from inside: rooms of the Lost Age's map 10, turned round and wetter than the Last Quays'. Doors 2 to 6 as outside.
    lower_rooms.py [--png OUT.png] [--write]"""
import argparse
import colorsys
import bleakwatch_rooms as R
import quays_rooms as Q
from port_veylan import tint


def soaked(row, k, c):
    """The same boards after the water has been at them: darker, greyer, and the mats gone green."""
    if row == 13: return [int(v) for v in c]
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if .17 < h < .85: return tint(c, .46, .50, .24)
    return tint(c, .085, .50 if l < .62 else .56, .30)


def room(*a, **k):
    make = Q.room(*a, **k)
    def soaked_room():
        q, Q.damp = Q.damp, soaked
        try: return make()
        finally: Q.damp = q
    return soaked_room


def store(p): [p.put(*Q.WOOD, x, z) for x, z in ((14, 26),)]


ROOMS = {'tamsin': (room(31, 1, 14, 13, 2, ((39, 13), (40, 13)), (39, 11), (38, 8), flip=True), 0, 0),
         'hale': (room(2, 1, 12, 10, 3, ((9, 10), (10, 10)), (9, 8), (6, 5), flip=True), 24, 0),
         'empty': (room(17, 1, 10, 13, 4, ((22, 13), (23, 13)), (22, 11), (22, 9), flip=True), 46, 0),
         'shop': (room(2, 40, 14, 10, 5, ((6, 49), (7, 49)), (6, 47), (12, 44), flip=True), 0, 23),
         'store': (room(2, 19, 16, 16, 6, ((10, 34), (11, 34)), (10, 32), (10, 24), None, store, flip=True), 25, 22)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args()
    p, spots = R.build(10, ROOMS, soaked, (60, 39)); print(spots)
    p.event[29, 38] = 44                                             # the box of nails that Bram of Reedhaven wants
    if args.png: R.picture(p, args.png)
    if args.write:
        from tla_import import MAPS, TLA
        (MAPS / 'fab_lower_rooms').mkdir(exist_ok=True)
        print(p.write('fab_lower_rooms', 'Field_FabLowerRooms', 'Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/lower_rooms.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                      anims='games/tbs/src/map/fab_lower_rooms/tileset_anims.script.lz'))
        (MAPS / 'fab_lower_rooms/tileset_anims.tsv').write_text((TLA / 'map/map_010/animation.tsv').read_text())
