#!/usr/bin/env python3
"""Bleakwatch's four rooms, from pieces of the Lost Age's snow village houses (map 252): Corvus's hall, Maud and Wen's house, the inn and the store.

They stand on one map, so they cost one row. `SPOTS` gives where the party comes in, where people stand and what can be looked at, in pixels of it.
"""
import argparse
import numpy as np
from PIL import Image
from tla_import import MAPS, ROOT, TLA, viewer
from tla_rooms import Room
from port_veylan import tint

N, ART, NAME = 252, 'fab_bleakwatch_rooms', 'Field_FabBleakwatchRooms'
# each with every square it is drawn on: `cut` below finds any that lose an edge
BED, TABLE, SMALL, CRATE, KEG, POT = (5, 44, 4, 3), (10, 46, 3, 2), (9, 27, 4, 2), (52, 3, 2, 3), (12, 23, 1, 1), (30, 15, 1, 1)


def colour(row, k, c):
    """Salt cold: the stone goes violet, wood and cloth keep a little warmth, the lamps all of theirs."""
    import colorsys
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if s > .75 and l < .62 and h < .17:
        return [int(v) for v in c]
    if .42 < h < .75:
        return tint(c, .69, .72, .42)
    if .25 < h <= .42:
        return tint(c, .47, .7, .5)
    return tint(c, None, .82, .66)


def crate(p, x, z):
    """One crate, without the scrap of a basket that shares its last square."""
    p.put(*CRATE, x, z)
    q = (z + 2 - p.z, x + 1 - p.x)
    p.art[2][q] = p.metatile((*p.metatiles[int(p.art[2][q])][:3], 0))


def hall():
    """The town's own room. The two iron warriors are gone; the sacks stand in rows, and the desk is the only thing with a lamp on it."""
    p = Room(N, 20, 19, 17, 16, colour)
    p.clear(24, 25, 2, 3); p.clear(30, 25, 2, 3)
    for x, z in ((24, 30), (31, 27), (31, 30)):
        crate(p, x, z)
    p.put(*POT, 23, 26); p.put(*KEG, 33, 25); p.put(*KEG, 33, 26)
    p.door(2, (27, 33), (28, 33))
    p.read = {40: [(27, 26), (28, 26)], 41: [(24, 32), (25, 32)]}
    p.at, p.who, p.other = (28, 31), (28, 24), None
    return p


def home():
    """Three beds in a house for three; one is made and not slept in."""
    p = Room(N, 39, 1, 17, 14, colour)
    p.clear(47, 3, 3, 3); p.clear(51, 3, 3, 3); p.clear(43, 10, 6, 3)
    p.put(*BED, 43, 10); p.put(*TABLE, 48, 6); p.put(*KEG, 52, 4); p.put(*POT, 49, 11)
    p.door(3, (52, 11), (53, 11))
    p.flip()
    p.read = {42: [(48, 7), (49, 7), (50, 7)], 43: [(44, 12), (45, 12)]}
    p.at, p.who, p.other = (52, 9), (47, 5), (47, 9)
    return p


def shop():
    """Picks, sacks and barrels: what a salt town needs, on the counter by the lamp."""
    p = Room(N, 2, 19, 17, 16, colour)
    p.clear(5, 28, 3, 4); p.clear(6, 25, 1, 3)
    crate(p, 6, 27); p.put(*KEG, 6, 30); p.put(*KEG, 7, 30); p.put(*POT, 12, 29)
    p.door(4, (10, 31), (11, 31))
    p.at, p.who, p.other = (10, 29), (11, 25), None
    return p


def inn():
    """The same walls the other way round, and beds where the store has its counter."""
    p = Room(N, 2, 19, 17, 16, colour)
    p.clear(9, 27, 4, 2); p.clear(12, 22, 2, 2); p.clear(10, 22, 2, 2); p.clear(5, 28, 3, 4); p.clear(6, 25, 1, 3); p.clear(7, 27, 1, 1)
    p.put(*BED, 5, 28); p.put(*SMALL, 9, 24); p.put(*POT, 12, 29)
    p.door(5, (10, 31), (11, 31))
    p.flip()
    p.at, p.who, p.other = (10, 29), (11, 25), None
    return p


ROOMS = {'hall': (hall, 0, 0), 'home': (home, 18, 0), 'shop': (shop, 0, 17), 'inn': (inn, 18, 17)}


OURS = ROOMS


def build(N=N, ROOMS=ROOMS, colour=colour, size=(36, 34)):
    whole, spots = Room(N, 0, 0, *size, colour), {}
    for a in whole.art:
        a[:] = whole.blank
    whole.event[:], whole.shape[:] = 255, whole.level(0)
    for name, (make, X, Z) in ROOMS.items():
        p = make()
        p.solid()
        p.seal()
        for k, squares in p.read.items() if hasattr(p, 'read') else ():
            p.look(k, *squares)
        h, w = p.event.shape
        assert X + w <= whole.w and Z + h <= whole.h, name
        for i, j in np.ndindex(h, w):
            for l in range(3):
                whole.art[l][Z + i, X + j] = whole.metatile(p.metatiles[int(p.art[l][i, j])])
            whole.event[Z + i, X + j] = p.event[i, j]
            s = p.shapes[int(p.shape[i, j])]
            if s not in whole.shapes:
                whole.shapes.append(s)
            whole.shape[Z + i, X + j] = whole.shapes.index(s)
        spots[name] = {k: tuple(int(a + b) for a, b in zip(p.spot(v[0] * 16 + 8, v[1] * 16 + 8), (X * 16, Z * 16))) for k, v in dict(at=getattr(p, 'at', None), who=getattr(p, 'who', None), other=getattr(p, 'other', None)).items() if v}
    if ROOMS is OURS:                                               # Bleakwatch's own, and nobody else's who builds with this
        for x, z in ((5, 11), (5, 25), (12, 8)): whole.event[z, x] = 0  # bare floor that stopped people (the collision scan, 25 December 2026)
        whole.event[2, 18:28] = 255                                  # the inn's back wall, which could be stood on
    empty = int(np.bincount(Room(N, 0, 0, 64, 64).art[2].ravel()).argmax())
    whole.art[2][whole.art[2] == whole.blank] = empty
    return whole, spots


def picture(p, name, k=2):
    flat = lambda f: f.reshape(16, 32, 8, 8).swapaxes(1, 2).reshape(128, 256) if isinstance(f, np.ndarray) else np.array(Image.open(f))
    sheets = [flat(f) for f in p.files[1:4]]
    im = np.zeros((p.h * 16, p.w * 16, 3), np.uint8)
    C = p.colours.astype(np.uint8)
    for l in (0, 1, 2):
        for z, x in np.ndindex(p.h, p.w):
            for q, e in enumerate(p.metatiles[int(p.art[l][z, x])]):
                n = p.header[7 + l] * 512 + (e & 1023) - 512
                if not e or not 0 <= n < 1536:
                    continue
                a = sheets[n // 512]
                w = a.shape[1] // 8
                t = a[n % 512 // w * 8:n % 512 // w * 8 + 8, n % 512 % w * 8:n % 512 % w * 8 + 8]
                t = t[::-1] if e & 2048 else t
                t = t[:, ::-1] if e & 1024 else t
                o = im[z * 16 + q // 2 * 8:z * 16 + q // 2 * 8 + 8, x * 16 + q % 2 * 8:x * 16 + q % 2 * 8 + 8]
                c = C[(e >> 12) % 14][t % 16]
                if e >> 12 in (12, 13):
                    o[t % 16 > 0] = np.minimum(255, o[t % 16 > 0].astype(int) + c[t % 16 > 0] // 2)
                else:
                    o[t % 16 > 0] = c[t % 16 > 0]
    for z, x in np.ndindex(p.h, p.w):
        e = int(p.event[z, x])
        if e == 255 and k > 1:
            im[z * 16 + 6:z * 16 + 10, x * 16 + 6:x * 16 + 10] = (255, 0, 0)
        elif e and k > 1:
            im[z * 16 + 5:z * 16 + 11, x * 16 + 5:x * 16 + 11] = (0, 255, 0)
    Image.fromarray(im).resize((p.w * 16 * k, p.h * 16 * k), 0).save(name)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    p, spots = build()
    print(spots)
    if args.png:
        picture(p, args.png)
    if args.write:
        (MAPS / ART).mkdir(exist_ok=True)
        print(p.write(ART, NAME, 'Our own rooms from Lost Age pieces: tools/ashfall_devkit/map_factory/bleakwatch_rooms.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                      anims=f'games/tbs/src/map/{ART}/tileset_anims.script.lz'))
        (MAPS / ART / 'tileset_anims.tsv').write_text((TLA / f'map/map_{N}/animation.tsv').read_text())
