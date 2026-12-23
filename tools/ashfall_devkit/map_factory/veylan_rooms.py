#!/usr/bin/env python3
"""The five houses of Port Veylan, from Alhafra's rooms (Lost Age map 90).

No daylight comes in at these windows: the beams are taken out, and what light
there is comes from lamps. The mother on the quay keeps hers in the window.
"""
import numpy as np
from tla_import import Place
from port_veylan import tint

WALL, SUN, LAMP = 255, 12, 13
NOTE = 'Rooms from the Lost Age (map 90), rearranged: tools/ashfall_devkit/map_factory/veylan_rooms.py'
ART = 'Field_FabVeylanRooms'


def colour(row, k, c):
    if row == 0 and k == 15:
        return [80, 64, 136]                # the windows, on a dark that is always there
    if row in (0, 1, 9):
        return tint(c, None, .92, .62)      # plaster and matting, less yellow
    return tint(c, None, .96, .82)


def room(x, z, w, h):
    p = Place(90, x, z, w, h)
    for i in range(h):
        for j in range(w):
            m = int(p.art[1][i, j])
            if m < len(p.metatiles) and any(e and e >> 12 == SUN for e in p.metatiles[m]):
                p.art[1][i, j] = p.metatile((0, 0, 0, 0))
    p.exits = {}
    for i, j in np.argwhere((p.event != 0) & (p.event < 200)):
        p.exits[int(p.event[i, j])] = p.exits.get(int(p.event[i, j]), []) + [(int(j), int(i))]
        p.event[i, j] = 0
    p.event[p.event == 200] = 0
    # Nothing is walked on outside the rooms.
    light = Place(90, 0, 0, 60, 60).art[1]
    blank = p.metatiles[int(np.bincount(light.ravel()).argmax())]           # what this map draws where there is nothing
    empty = {k for k, m in enumerate(p.metatiles) if not any(m) or m == blank}
    for i in range(h):
        for j in range(w):
            if all(int(a[i, j]) in empty for a in p.art) and p.event[i, j] == 0:
                p.event[i, j] = WALL
    p.colours = np.array([[colour(r, k, c) for k, c in enumerate(row)] for r, row in enumerate(p.colours)])
    return p


def door(p, old, new):
    for x, z in p.exits[old]:
        p.event[z, x] = new


def plaster(p, x0, x1, z0, z1, like):
    """Close a doorway with the wall beside it."""
    for z in range(z0, z1):
        for x in range(x0, x1):
            p.art[0][z, x] = p.art[0][z, like]
            p.art[1][z, x] = p.art[2][z, x] = p.metatile((0, 0, 0, 0))
            p.event[z, x] = WALL


def put(p, x, z, w, h, to_x, to_z, whole=[]):
    """Furniture from anywhere in Alhafra's rooms, set down here."""
    if not whole:
        whole.append(Place(90, 0, 0, 60, 60))
    f = whole[0]
    for j in range(h):
        for i in range(w):
            if any(f.metatiles[int(f.art[2][z + j, x + i])]):
                p.art[2][to_z + j, to_x + i] = f.art[2][z + j, x + i]
                p.shape[to_z + j, to_x + i] = f.shape[z + j, x + i]
                e = int(f.event[z + j, x + i])
                p.event[to_z + j, to_x + i] = e if e > 241 else 0


def mirror(p):
    """The same walls the other way round."""
    for l in range(3):
        a = p.art[l][:, ::-1].copy()
        for i, j in np.ndindex(a.shape):
            m = p.metatiles[int(a[i, j])]
            a[i, j] = p.metatile(m if not any(m) else (m[1] ^ 1024, m[0] ^ 1024, m[3] ^ 1024, m[2] ^ 1024))
        p.art[l] = a
    p.event = p.event[:, ::-1].copy()
    p.shape = p.shape[:, ::-1].copy()
    assert all(p.shapes[int(k)][0] in (0, 1, 2, 7, 8, 9) for k in np.unique(p.shape)), 'slopes need turning too'


def gone(p, x0, x1, z0, z1):
    for a in p.art:
        a[z0:z1, x0:x1] = p.metatile((0, 0, 0, 0))
    p.event[z0:z1, x0:x1] = WALL


def build():
    home = room(0, 0, 15, 13)                       # the mother on the quay
    door(home, 7, 1)
    shop = room(14, 0, 15, 13)                      # the lodging house
    for i in range(3):                              # its lamp, and the one in her window
        for j in range(3):
            home.art[1][1 + i + 1, 6 + j] = home.metatile(shop.metatiles[int(shop.art[1][5 + i, 6 + j])])
    door(shop, 8, 1)
    store = room(29, 0, 15, 13)
    door(store, 9, 1)
    net = room(0, 25, 15, 11)                       # the netmaker, above the net store
    door(net, 16, 1)
    door(net, 15, 20)
    pilot = room(0, 11, 54, 35)                     # the house with the tower
    door(pilot, 1, 1)
    for x, z in pilot.exits[5]:
        gone(pilot, x, x + 1, z, z + 1)
    pilot.event[5, 46:49] = 20                      # the lookout's window
    for a, b in ((2, 2), (17, 3), (6, 4), (12, 5), (13, 6), (14, 7)):
        door(pilot, a, b)
    plaster(pilot, 10, 13, 4, 7, 15)
    plaster(pilot, 18, 21, 4, 7, 15)
    gone(pilot, 2, 15, 16, 24)                      # Alhafra's other rooms
    gone(pilot, 41, 54, 26, 35)
    # A crate and a pot by the netmaker's wall.
    for x, a in ((10, 15), (11, 16)):
        net.art[2][7, x], net.event[7, x], net.shape[7, x] = net.metatile(pilot.metatiles[int(pilot.art[2][10, a])]), int(pilot.event[10, a]), net.level(2)
    # Our own furnishing: beds at the inn, a table and stool up in the lookout, stores below it.
    put(shop, 6, 4, 3, 3, 3, 7)
    put(shop, 6, 4, 3, 3, 9, 7)
    put(net, 10, 41, 2, 2, 6, 6)
    put(pilot, 10, 41, 2, 3, 49, 6)
    put(pilot, 20, 20, 2, 2, 47, 16)
    home.event[6, 6:9] = WALL                       # the bed is not for walking over
    mirror(home)
    mirror(store)
    out = {'storehouse': store, 'lodging': shop, 'netmaker': net, 'quay_home': home, 'pilot_home': pilot}
    for name, p in out.items():
        p.seal()
        label = 'Field_FabVeylan' + name.title().replace('_', '')
        print(name, p.write(f'fab_veylan_{name}', label, NOTE, own_art=ART if name == 'storehouse' else False,
                            blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                            anims='games/tbs/src/map/fab_veylan_storehouse/tileset_anims.script.lz'), p.exits)
    return out


if __name__ == '__main__':
    build()
