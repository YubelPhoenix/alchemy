#!/usr/bin/env python3
"""Caer Vareth's own rooms from pieces of the Lost Age's palace (map 191): pale stone, lamps for daylight, no two alike."""
import numpy as np
from tla_import import MAPS
from tla_rooms import Room
from port_veylan import tint

CASE, TABLE, STOOL = (10, 2, 2, 3), (4, 6, 2, 2), (3, 4, 1, 1)
ART = 'Field_FabCourtRooms'


def colour(row, k, c):
    return tint(c, None, .96, .84)


def furnished(p):
    """This map keeps a different empty square for furniture than for light; `Room.clear` leaves the light's."""
    whole = Room(191, 0, 0, 64, 64).art[2]
    p.art[2][p.art[2] == p.blank] = int(np.bincount(whole.ravel()).argmax())


def build():
    r = {}
    p = r[9] = Room(191, 0, 1, 16, 13, colour)              # the court's rolls, and the man who keeps them
    p.clear(7, 6, 2, 3); p.clear(10, 6, 2, 3); p.clear(8, 8, 4, 2, light=True)
    p.put(*CASE, 8, 6); p.put(*CASE, 10, 6)
    p.put(*STOOL, 6, 5)
    p.door(1, (5, 13))
    furnished(p)
    p.flip()
    p.at, p.who = p.spot(88, 196), p.spot(120, 136)
    for p in r.values():
        p.solid()
        p.seal()
    return r


if __name__ == '__main__':
    for n, p in build().items():
        name = f'fab_caer_vareth_in{n:02d}'
        for f in (MAPS / name).glob('*'):
            if f.suffix in ('.png', '.tsv'):
                f.unlink()
        print(name, p.write(name, f'Field_FabCaerVarethIn{n:02d}', 'Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/caer_vareth_rooms.py',
                            own_art=ART if n == 9 else False, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                            anims='games/tbs/src/map/map_037/tileset_anims.script.lz'), 'door', p.at, 'person', p.who)
