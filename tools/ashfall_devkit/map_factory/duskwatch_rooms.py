#!/usr/bin/env python3
"""Two houses of Duskwatch from inside: map 192 of the Lost Age, the rooms of the very houses the city is built of. Doors 2 (the warm room) and 3 (the inn), as outside.
duskwatch_rooms.py [--png OUT.png] [--write]"""
import argparse
import colorsys
import bleakwatch_rooms as R
from port_veylan import tint
from tla_rooms import Room


def firelight(row, k, c):
    """marble by the light of the vent: wine cloth, honey walls, a dim green floor"""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if .72 <= h or h < .04: return tint(c, .95, .58, .55)
    if .5 <= h < .72: return tint(c, .62, .52, .3)
    if .2 < h < .5: return tint(c, .10, .60, .28) if s < .45 else tint(c, .12, .5, .35)
    return tint(c, .09, .74, .5)


def room(x, z, w, h, door, squares, flip=False):
    def make(): p = Room(192, x, z, w, h, firelight); p.door(door, *squares); p.read = {}; p.flip() if flip else None; return p
    return make


ROOMS = {'warm': (room(20, 1, 14, 12, 2, ((26, 11), (27, 11))), 0, 0), 'inn': (room(20, 1, 14, 12, 3, ((26, 11), (27, 11)), True), 18, 0)}
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args(); p, spots = R.build(192, ROOMS, firelight, (34, 20)); print(spots)
    if args.png: R.picture(p, args.png)
    if args.write:
        from tla_import import MAPS
        (MAPS / 'fab_duskwatch_rooms').mkdir(exist_ok=True); print(p.write('fab_duskwatch_rooms', 'Field_FabDuskwatchRooms', 'Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/duskwatch_rooms.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
