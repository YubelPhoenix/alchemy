#!/usr/bin/env python3
"""Eldermere's six houses: log cabins from pieces of the Lost Age (map 257), no two alike and none as they were there."""
from tla_import import MAPS
from tla_rooms import Room
from port_veylan import tint

BED, BEDS, TABLE, PAPERS, SMALL = (5, 32, 3, 3), (9, 9, 3, 5), (4, 8, 3, 3), (22, 10, 3, 3), (7, 55, 4, 4)
COUNTER, SACK, CRATE, PLANT = (14, 48, 5, 5), (30, 9, 1, 1), (4, 30, 1, 1), (4, 10, 1, 3)
ART = 'Field_FabCabinRooms'


def colour(row, k, c):
    if row == 0 and tuple(int(v) for v in c) in ((240, 232, 216), (160, 144, 120)):
        return [80, 64, 136] if c[0] > 200 else [56, 48, 96]          # the windows
    return tint(c, None, .97, .86)


def build():
    r = {}
    p = r[1] = Room(257, 1, 3, 14, 14, colour)              # the old woman, and the deed on her table
    p.clear(6, 10, 3, 4); p.clear(9, 9, 3, 5); p.clear(4, 8, 3, 3)
    p.put(*PAPERS, 5, 10); p.put(*BED, 9, 9); p.put(*CRATE, 11, 13)
    p.door(1, (6, 15), (7, 15)); p.flip()
    p.at, p.who = p.spot(112, 224), p.spot(152, 136)
    p = r[2] = Room(257, 24, 22, 16, 16, colour)            # she sews by the hearth
    p.clear(26, 26, 3, 5); p.clear(29, 29, 4, 3)
    p.put(*BED, 26, 26); p.put(*SACK, 35, 30); p.put(*SACK, 34, 30)
    p.door(1, (28, 36), (29, 36))
    p.at, p.who = p.spot(464, 564), p.spot(512, 424)
    p = r[3] = Room(257, 36, 3, 14, 13, colour)             # two beds, and one of them is his
    p.clear(39, 7, 4, 5)
    p.put(10, 27, 3, 2, 40, 9)
    p.door(1, (41, 14), (42, 14)); p.flip()
    p.at, p.who = p.spot(672, 212), p.spot(696, 136)
    p = r[4] = Room(257, 1, 21, 21, 19, colour)             # a bed for anyone who comes
    p.clear(15, 27, 4, 8); p.clear(10, 27, 3, 2)
    p.put(*COUNTER, 14, 26); p.put(*BED, 16, 32); p.put(*SMALL, 9, 27, light=False)
    p.door(1, (10, 38), (11, 38), (12, 38));
    p.at, p.who = p.spot(184, 594), p.spot(264, 446)
    p = r[5] = Room(257, 3, 44, 17, 15, colour)             # the seed grain, kept apart
    p.clear(7, 54, 4, 4, light=True); p.clear(5, 51, 2, 3)
    for x, z in ((8, 55), (9, 55), (7, 56), (8, 56), (9, 57), (5, 52), (6, 52), (5, 53)):
        p.put(*SACK, x, z)
    p.put(*CRATE, 6, 51)
    p.door(1, (14, 54), (15, 54));
    p.at, p.who = p.spot(238, 852), p.spot(264, 796)
    p = r[6] = Room(257, 17, 3, 17, 16, colour)             # he remembers the bells
    p.clear(28, 9, 3, 6); p.clear(22, 10, 3, 3); p.clear(22, 7, 3, 2)
    p.put(*BED, 28, 10); p.put(*SMALL, 21, 9); p.put(*CRATE, 30, 9)
    p.door(1, (27, 17), (28, 17)); p.flip()
    p.at, p.who = p.spot(448, 260), p.spot(424, 152)
    # The walls of these two were open: he could walk through them and out into the black (25 December 2026; watch/offmap.py looks for it everywhere).
    for n, walls in ((2, ((0, 0, 2, 16), (13, 0, 16, 16), (0, 0, 16, 3))), (4, ((0, 0, 3, 19), (18, 0, 21, 19), (0, 0, 21, 3), (0, 0, 7, 6), (14, 0, 21, 6), (3, 6, 4, 7)))):
        for x0, z0, x1, z1 in walls: q = r[n].event[z0:z1, x0:x1]; q[q == 0] = 255
    for p in r.values():
        p.solid()
        p.seal()
    # What is down the stairs.
    r[4].look(20, (5, 29), (6, 29), (7, 29)); r[5].look(20, (6, 49), (7, 49), (8, 49)); r[6].look(20, (27, 8), (28, 8), (29, 8))
    return r


if __name__ == '__main__':
    rooms = build()
    for n, p in rooms.items():
        name = f'fab_eldermere_in{n:02d}'
        for f in (MAPS / name).glob('*'):
            if f.suffix in ('.png', '.tsv') and n != 5:
                f.unlink()
        print(name, p.write(name, f'Field_FabEldermereIn{n:02d}', 'Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/eldermere_rooms.py',
                            own_art=ART if n == 5 else False, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                            anims='games/tbs/src/map/fab_eldermere_in05/tileset_anims.script.lz'), 'door', p.at, 'person', p.who)
    (MAPS / 'fab_eldermere_in05/tileset_anims.tsv').write_text((MAPS.parents[2] / 'tla/src/map/map_206/animation.tsv').read_text())
