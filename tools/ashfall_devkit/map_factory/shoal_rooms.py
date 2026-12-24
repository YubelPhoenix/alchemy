#!/usr/bin/env python3
"""The four huts of the Shoal-Market from inside: map 131 of the Lost Age, the very rooms of the huts the market is built of. Doors 2 to 5 as outside."""
import argparse
import colorsys
import bleakwatch_rooms as R
from port_veylan import tint
from tla_rooms import Room


def lamplight(row, k, c):
    """bleached sailcloth walls and trodden sand under one lamp"""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if .5 <= h < .85:
        return tint(c, .64, .5, .22)
    if .2 < h < .5:
        return tint(c, .42, .5, .22)
    return tint(c, .10, .62, .32)


def room(x, z, w, h, door, squares, read=None, flip=False):
    def make():
        p = Room(131, x, z, w, h, lamplight); p.door(door, *squares)
        if flip:
            p.flip()
        p.read = read or {}
        return p
    return make


HUTS = {'twin': (room(27, 17, 16, 14, 2, ((31, 28), (32, 28))), 0, 0), 'mender': (room(21, 1, 11, 11, 3, ((26, 10), (27, 10))), 18, 0),
        'finds': (room(2, 1, 11, 11, 4, ((6, 10), (7, 10)), {44: [(4, 8), (5, 8)]}), 0, 18), 'lamp': (room(2, 1, 11, 11, 5, ((6, 10), (7, 10)), {45: [(9, 7), (10, 7)]}, True), 18, 18)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args()
    p, _ = R.build(131, HUTS, lamplight, (32, 32))
    if args.png:
        R.picture(p, args.png)
    if args.write:
        import shutil
        from tla_import import MAPS, TLA
        print(p.write('fab_shoal_rooms', 'Field_FabShoalRooms', 'Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/shoal_rooms.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                      anims='games/tbs/src/map/fab_shoal_rooms/tileset_anims.script.lz'))
        shutil.copy(TLA / 'map/map_131/animation.tsv', MAPS / 'fab_shoal_rooms' / 'tileset_anims.tsv')
