#!/usr/bin/env python3
"""Mirehaven's four rooms, from pieces of the Lost Age's stilt houses (map 146): Tilly and Hobb's, the house the nine sleep in, Nan's at the
end of the pier, and the net store on the island. One map, one row; doors 2 to 5 as on the village's map."""
import argparse
import colorsys
import bleakwatch_rooms as R
from port_veylan import tint
from tla_import import MAPS
from tla_rooms import Room

N, ART, NAME = 146, 'fab_mirehaven_rooms', 'Field_FabMirehavenRooms'
KEG, WOOD, CRATES = (10, 6, 1, 1), (4, 9, 3, 2), (20, 4, 3, 3)


def colour(row, k, c):
    """Lamplight on old reed: brown and low, the windows full of night."""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if l > .93:
        return [88, 72, 136]                                        # the sky in the windows
    if .2 < h < .55:
        return tint(c, .42, .5, .32)
    if .55 <= h < .8:
        return tint(c, .7, .62, .4)
    if s > .7 and (h < .05 or h > .95):
        return tint(c, .04, .6, .5)
    return tint(c, .085, .62, .52)


def home():
    p = Room(N, 5, 18, 13, 11, colour, sun=(12, 13))
    p.door(2, (8, 27), (9, 27))
    p.read = {40: [(8, 23), (9, 23), (10, 23)]}
    return p


def nine():
    p = Room(N, 22, 18, 9, 11, colour, sun=(12, 13))
    p.door(3, (25, 27), (26, 27))
    p.flip()
    p.read = {41: [(25, 23), (26, 23)]}
    return p


def nan():
    p = Room(N, 4, 2, 9, 11, colour, sun=(12, 13))
    p.clear(9, 8, 3, 3)
    p.door(4, (7, 11), (8, 11))
    p.read = {42: [(8, 6), (9, 6)]}
    return p


def store():
    p = Room(N, 33, 2, 9, 11, colour, sun=(12, 13))
    p.door(5, (36, 11), (37, 11))
    p.flip()
    p.read = {43: [(36, 5), (37, 5)]}
    return p


HATCH = (5 * 16 + 2, 21 * 16)                              # the way down to the salt mine, in the middle of Tilly's floor
# far enough apart that none is seen from another
ROOMS = {'home': (home, 0, 18), 'nine': (nine, 20, 0), 'nan': (nan, 0, 0), 'store': (store, 22, 18)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    p, _ = R.build(N, ROOMS, colour, (32, 30))
    from weighhouse import Bench
    from salt_vein import hatch
    b = Bench(p); hole = hatch(); 
    import numpy as np
    px = hole[hole[..., 3] > 0][:, :3].astype(int)                          # no row is free here: the one of the house's own nearest to it
    b.rows['hatch'] = min((r for r in b.taken if r not in (12, 13)), key=lambda r: np.abs(px[:, None] - p.colours[r, 1:16].astype(int)).sum(-1).min(1).sum())
    b.put('hatch', hole, *HATCH)
    for x in (HATCH[0] // 16, HATCH[0] // 16 + 1): p.event[HATCH[1] // 16, x] = 6
    p.files = [p.files[0], *(b.S[k * 512:k * 512 + 512] for k in range(3)), p.files[4]]; p.colours = p.colours.astype(int) & 248
    if args.png:
        R.picture(p, args.png)
    if args.write:
        print(p.write(ART, NAME, 'Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/mirehaven_rooms.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
