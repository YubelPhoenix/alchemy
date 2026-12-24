#!/usr/bin/env python3
"""Deep Berth's rooms from pieces of the Lost Age: the seven stilt houses (map 161, the insides of the very houses the harbour is built of) and
the harbour mistress's ship (map 92, the inside of that ship). Doors 2 to 9 are numbered as on the harbour's own map; 10 and 11 are the stairs below."""
import argparse
import colorsys
import bleakwatch_rooms as R
from port_veylan import tint
from tla_rooms import Room

SPOTS = {}


def lamplight(row, k, c):
    """Old timber under lamps: brown and low, the fires kept."""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if row in (12, 13):
        return [int(v) for v in c]
    if row == 2 and l > .93:
        return [88, 72, 136]                                        # the sky in the windows
    if .2 < h < .55:
        return tint(c, .44, .62, .3)
    if .55 <= h < .9:
        return tint(c, .7, .6, .3)
    if h < .05 and s > .6:
        return tint(c, .03, .7, .6)
    return tint(c, .085, .66, .45)


def below(row, k, c):
    """The ship: darker boards, the green floor gone to grey, the good carpet kept."""
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if row == 12:
        return tint(c, .09, .72, .4)
    if .5 < h < .75 and s > .5:
        return tint(c, .93, .55, .45)
    if .16 < h < .5:
        return tint(c, .09, .5, .16)
    return tint(c, .06, .56, .42)


def room(x, z, w, h, door, squares, read=None, flip=False, clear=()):
    def make():
        p = Room(161, x, z, w, h, lamplight, sun=(13,))
        for c in clear:
            p.clear(*c)
        p.door(door, *squares)
        if flip:
            p.flip()
        p.read = read or {}
        return p
    return make


HOUSES = {
    'inn': (room(30, 1, 14, 11, 2, ((33, 11), (34, 11)), {40: [(42, 7), (42, 8)]}), 0, 0),
    'store': (room(1, 16, 13, 11, 3, ((8, 26), (9, 26))), 22, 0),
    'home': (room(1, 1, 12, 11, 4, ((6, 11), (7, 11)), {41: [(5, 4), (6, 4)]}), 44, 0),
    'boatman': (room(14, 1, 15, 11, 5, ((23, 11), (24, 11)), {42: [(18, 4), (19, 4)], 48: [(26, 9)]}, True), 0, 17),
    'arms': (room(16, 16, 12, 11, 6, ((21, 26), (22, 26))), 22, 17),
    'berit': (room(29, 15, 11, 12, 8, ((34, 26), (35, 26)), {43: [(34, 20), (35, 20), (34, 21), (35, 21)]}, True), 44, 17),
    'long': (room(1, 29, 16, 17, 7, ((8, 45), (9, 45))), 20, 34),
}


def ship():
    p = Room(92, 18, 2, 14, 43, below, sun=(13,))
    p.door(9, (25, 12)); p.event[3:5, 10] = 10; p.event[14, 9] = 11                      # the stairs keep their slope
    p.read = {45: [(23, 39)], 47: [(23, 8)], 46: [(21, 26), (22, 26), (23, 26)]}
    return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args()
    p, spots = R.build(161, HOUSES, lamplight, (61, 52)); q, _ = R.build(92, {'ship': (ship, 0, 0)}, below, (14, 43))
    stair = Room(92, 18, 2, 14, 43); q.shapes.append(stair.shapes[int(stair.shape[14, 10])]); q.shape[14, 10] = len(q.shapes) - 1
    q.event[14, 10] = 0                                             # the lowest stair is trodden on
    if args.png:
        R.picture(p, args.png); R.picture(q, args.png.replace('.png', '_ship.png'))
    if args.write:
        import shutil
        from tla_import import MAPS, TLA
        for m, n, art, name in ((p, 161, 'fab_deepberth_rooms', 'Field_FabDeepberthRooms'), (q, 92, 'fab_deepberth_ship', 'Field_FabDeepberthShip')):
            moving = (TLA / f'map/map_{n:03}/animation.tsv').exists()
            print(m.write(art, name, 'Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/deepberth_rooms.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                          anims=f'games/tbs/src/map/{art}/tileset_anims.script.lz' if moving else None))
            if moving:
                shutil.copy(TLA / f'map/map_{n:03}/animation.tsv', MAPS / art / 'tileset_anims.tsv')
