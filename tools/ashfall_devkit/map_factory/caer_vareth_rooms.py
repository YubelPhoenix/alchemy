#!/usr/bin/env python3
"""Caer Vareth's own rooms from pieces of the Lost Age's palace (map 191): pale stone, lamps for daylight, no two alike."""
import numpy as np
from tla_import import MAPS
from tla_rooms import Room
from port_veylan import tint

CASE, TABLE, STOOL, FLOWERS = (10, 2, 2, 3), (4, 6, 2, 2), (3, 4, 1, 1), (57, 8, 2, 2)
BED, QUILT, DRESSER = (17, 4, 2, 3), (52, 6, 3, 3), (21, 4, 2, 2)
POT, STOVE, RACK, COUNTER, BASKET, PICTURE, KING = (20, 5, 1, 1), (28, 4, 1, 1), (29, 4, 1, 2), (31, 4, 1, 2), (32, 4, 1, 1), (41, 2, 2, 2), (50, 24, 1, 2)
ART = 'Field_FabCourtRooms'


def colour(row, k, c):
    return tint(c, None, .96, .84)


def hang(p, x, z, w, h, to_x, to_z):
    """Something on the wall, which this map paints on the wall itself."""
    whole = Room(191, 0, 0, 64, 64)
    for l in (0, 1):
        for j, i in np.ndindex(h, w):
            p.art[l][to_z + j - p.z, to_x + i - p.x] = whole.art[l][z + j, x + i]


def scholar():
    """The palace's writing room, bare but for its walls and carpet."""
    p = Room(191, 0, 1, 16, 13, colour)
    for x, z in ((4, 2), (7, 2), (10, 2), (7, 6), (10, 6)):
        p.clear(x, z, 2, 3)
    p.clear(3, 4, 1, 1); p.clear(4, 6, 2, 2); p.clear(8, 8, 4, 2, light=True)
    p.door(1, (5, 13))
    return p


def chamber():
    """The palace's bedchamber, bare but for its carpets."""
    p = Room(191, 48, 1, 16, 13, colour)
    p.clear(52, 6, 3, 3); p.clear(57, 8, 2, 2); p.clear(58, 4, 2, 3)
    p.door(1, (54, 13))
    return p


def build():
    r = {}
    p = r[1] = scholar()                        # two men who will not eat at one table
    p.put(*TABLE, 4, 6); p.put(*STOOL, 6, 6); p.put(*TABLE, 9, 7); p.put(*STOOL, 11, 7)
    p.put(*DRESSER, 10, 3); p.put(*BED, 4, 2); p.put(*POT, 7, 4)
    p.at, p.who = (5, 11), (8, 6)
    p = r[2] = chamber()                        # she remembers the old king
    p.put(*QUILT, 52, 6); p.put(*FLOWERS, 57, 8); p.put(*CASE, 58, 4)
    p.at, p.who = (54, 11), (56, 7)
    p = r[3] = chamber()                        # hers, and her son's, made and not slept in
    p.put(*BED, 52, 6); p.put(*BED, 58, 7); p.put(*DRESSER, 58, 5); p.put(*STOOL, 57, 7)
    p.flip()
    p.at, p.who = (54, 11), (56, 8)
    p = r[4] = scholar()                        # the banners he mends
    hang(p, *PICTURE, 4, 2); hang(p, *PICTURE, 10, 2); p.put(*TABLE, 4, 6); p.put(*TABLE, 9, 5); p.put(*TABLE, 11, 5)
    p.put(*DRESSER, 7, 3); p.put(*STOOL, 8, 6)
    p.at, p.who = (5, 11), (10, 7)
    p = r[5] = Room(191, 15, 1, 20, 14, colour)  # water from the palace well, once
    p.clear(17, 7, 5, 3); p.clear(29, 8, 1, 2); p.clear(31, 8, 1, 2)
    p.put(*FLOWERS, 19, 7); p.put(*TABLE, 29, 7); p.put(*POT, 28, 8); p.put(*POT, 28, 9); p.put(*POT, 32, 9)
    p.door(1, (30, 14)); p.flip()
    p.at, p.who = (30, 12), (30, 6)
    p = r[6] = Room(191, 15, 1, 20, 14, colour)  # stew, and a bed for whoever asks
    p.clear(29, 8, 1, 2); p.clear(31, 8, 1, 2)
    p.put(*TABLE, 30, 8); p.put(*STOOL, 29, 9)
    p.door(1, (30, 14))
    p.at, p.who, p.other = (30, 12), (30, 6), (23, 7)
    p = r[7] = scholar()                        # needles and thread
    p.put(*CASE, 4, 2); p.put(*CASE, 6, 2); p.put(*CASE, 10, 2)
    for x in (3, 5, 7):
        p.put(*TABLE, x, 6)
    p.put(*BASKET, 9, 7); p.put(*BASKET, 12, 4)
    p.flip()
    p.at, p.who = (5, 11), (6, 5)
    p = r[8] = Room(191, 45, 16, 18, 20, colour)  # the hearing house, before the first kings
    p.clear(52, 18, 4, 6, light=True)
    p.put(*CASE, 52, 20); p.put(*CASE, 54, 20); p.put(*TABLE, 53, 24)
    for x, z in ((51, 27), (56, 27), (51, 29), (56, 29)):
        p.put(*STOOL, x, z)
    p.door(1, (52, 35), (53, 35), (54, 35), (55, 35))
    p.at, p.who, p.other = (53, 33), (53, 26), (55, 27)
    p = r[9] = scholar()                        # the court's rolls, and the man who keeps them
    for x in (4, 7, 10):
        p.put(*CASE, x, 2)
    p.put(*CASE, 8, 6); p.put(*CASE, 10, 6); p.put(*TABLE, 4, 6)
    p.put(*STOOL, 3, 4); p.put(*STOOL, 6, 5)
    p.flip()
    p.at, p.who = (5, 11), (7, 8)
    for n, p in r.items():
        whole = Room(191, 0, 0, 64, 64).art[2]
        p.art[2][p.art[2] == p.blank] = int(np.bincount(whole.ravel()).argmax())
        if n != 8:
            p.solid()
        p.seal()
        p.at, p.who = (p.spot(x * 16 + 8, z * 16 + 8) for x, z in (p.at, p.who))
        if hasattr(p, 'other'):
            p.other = p.spot(p.other[0] * 16 + 8, p.other[1] * 16 + 8)
    return r


if __name__ == '__main__':
    for n, p in build().items():
        name = f'fab_caer_vareth_in{n:02d}'
        for f in (MAPS / name).glob('*'):
            if f.suffix in ('.png', '.tsv'):
                f.unlink()
        print(name, p.write(name, f'Field_FabCaerVarethIn{n:02d}', 'Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/caer_vareth_rooms.py',
                            own_art=ART if n == 9 else False, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                            anims='games/tbs/src/map/map_037/tileset_anims.script.lz'), 'door', p.at, 'person', p.who, getattr(p, 'other', ''))
