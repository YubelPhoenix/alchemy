#!/usr/bin/env python3
"""Caer Vareth's own rooms from pieces of the Lost Age's palace (map 191): pale stone, lamps for daylight, no two alike."""
import numpy as np
from tla_import import MAPS
from tla_rooms import Room
from port_veylan import tint

CASE, TABLE, STOOL, FLOWERS = (10, 2, 2, 3), (4, 6, 2, 2), (3, 4, 1, 1), (57, 8, 2, 2)
BED, QUILT, DRESSER = (17, 4, 2, 3), (52, 6, 3, 3), (21, 4, 2, 2)
POT, STOVE, RACK, COUNTER, BASKET, PICTURE, KING = (20, 5, 1, 1), (28, 4, 1, 1), (29, 4, 1, 2), (31, 4, 1, 2), (32, 4, 1, 1), (41, 2, 2, 2), (50, 24, 1, 2)
DOOR = (0, 54, 2, 2)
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


def office():
    """The palace's little anteroom without its picture and its stairs, and two squares deeper: Maelis's office, behind the hearing house."""
    p = Room(191, 34, 1, 16, 11, colour)       # as wide as the screen, or the map's edge shows
    row = 6 - p.z
    for k in ('event', 'shape'):
        setattr(p, k, np.insert(getattr(p, k), [row + 1] * 2, getattr(p, k)[row], axis=0))
    p.art = [np.insert(a, [row + 1] * 2, a[row], axis=0) for a in p.art]
    p.h += 2
    wall, foot, near, floor = (int(p.art[0][z - p.z, x - p.x]) for x, z in ((38, 2), (37, 3), (41, 4), (41, 6)))
    for x in (41, 42):                              # no picture: a bare place on the wall
        p.art[0][2 - p.z, x - p.x], p.art[0][3 - p.z, x - p.x] = wall, foot
    for x in range(37, 47):
        for z in range(4, 9):
            p.art[0][z - p.z, x - p.x] = near if z == 4 else floor
            p.event[z - p.z, x - p.x], p.shape[z - p.z, x - p.x] = 0, p.level(0)
    p.art[2][6 - p.z:9 - p.z, 1:-1] = p.blank
    p.door(1, (42, 12))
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
    p.put(*TABLE, 55, 24)
    hang(p, *DOOR, 53, 21)                      # the steward's office, where the throne stood
    p.door(2, (53, 23), (54, 23)); p.read = {3: [(53, 22), (54, 22)]}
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
    p = r[10] = office()                        # the steward's own
    hang(p, 3, 6, 4, 3, 39, 6)
    hang(p, 29, 2, 1, 2, 42, 2)                 # a long rail with nothing on it
    for z in (2, 3):
        m = p.metatiles[int(p.art[0][z - p.z, 42 - p.x])]
        p.art[0][z - p.z, 41 - p.x] = p.metatile(tuple(e ^ 1024 for e in (m[1], m[0], m[3], m[2])))
    p.put(*CASE, 37, 2); p.put(*CASE, 45, 2); p.put(*TABLE, 40, 6); p.put(*STOOL, 41, 5); p.put(*COUNTER, 46, 6); p.put(*STOOL, 45, 7)
    p.read = {10: [(41, 3), (42, 3)], 11: [(46, 6), (46, 7)], 12: [(37, 4), (38, 4)], 13: [(40, 6), (41, 6), (40, 7), (41, 7)]}
    p.at, p.who = (42, 10), (42, 5)
    for n, p in r.items():
        whole = Room(191, 0, 0, 64, 64).art[2]
        p.art[2][p.art[2] == p.blank] = int(np.bincount(whole.ravel()).argmax())
        if n != 8:
            p.solid()
        p.seal()
        for k, squares in getattr(p, 'read', {}).items():
            p.look(k, *squares)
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
