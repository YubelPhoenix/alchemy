#!/usr/bin/env python3
"""The Sealed Infirmary of the Drowned Reach: the sick of the hill were shut in here and left. One stone ward and a side ward, from the Lost Age's map 191 (two rooms
of a palace nobody could tell this from now): the racks of armour are gone, beds stand where they were, and the colour has gone out of it. The door is 2.
    infirmary.py [--png OUT.png] [--write]"""
import argparse
import colorsys
import bleakwatch_rooms as R
from port_veylan import tint
from tla_rooms import Room

BED, BASIN, SHELF = (17, 4, 2, 3), (20, 5, 1, 1), (21, 4, 2, 2)


def cold(row, k, c):
    """Wet stone and old linen: violet to slate, gold wood to grey wood, and the lamps' own row left alone."""
    if row == 13: return [int(v) for v in c]
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if .05 < h < .2 and s > .5: return tint(c, .09, .52 if l < .7 else .74, .22)         # wood and bedding
    if .2 <= h < .5: return tint(c, .52, .52, .22)                                       # the green floor
    if h < .05 or h > .93: return tint(c, .97, .48, .3)
    return tint(c, .62, .56 if l < .8 else .66, .20)


def ward():
    p = Room(191, 16, 1, 18, 15, cold)
    for x, z, w, h in ((29, 4, 1, 2), (31, 4, 2, 2), (29, 8, 1, 2), (31, 8, 1, 2), (28, 4, 1, 1)): p.clear(x, z, w, h)
    for x, z in ((31, 4), (31, 7), (28, 8)): p.put(*BED, x, z)
    p.door(2, (30, 14))
    p.read = {40: [(20, 5)], 41: [(21, 5), (22, 5)], 42: [(28, 8), (29, 8), (28, 9), (29, 9), (28, 10), (29, 10)]}
    p.at, p.who, p.other = (30, 12), (22, 7), (18, 7)
    return p


ROOMS = {'ward': (ward, 0, 0)}
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args()
    p, spots = R.build(191, ROOMS, cold, (34, 26)); print(spots)
    if args.png: R.picture(p, args.png)
    if args.write:
        from tla_import import MAPS
        (MAPS / 'fab_infirmary').mkdir(exist_ok=True)
        print(p.write('fab_infirmary', 'Field_FabInfirmary', 'Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/infirmary.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
