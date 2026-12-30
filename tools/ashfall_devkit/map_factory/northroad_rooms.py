#!/usr/bin/env python3
"""The Northern Waystation's three rooms, from the original game's snow village (Imil, map row 0x36), with house_rooms.py's tools.

The refuge is the wide wooden house, the storehouse is dug into the cliff its door stands in, and the woodkeeper's is the small one, full of wood.
    northroad_rooms.py [--write] [--sheet FILE]      prints where the door, the people and the beds are, in pixels"""
import argparse, sys
import numpy as np
from pathlib import Path
import house_rooms as h
from house_rooms import Donor, House, WALL, finish, picture, write
h.DONOR = 'Field_Map052'
BOARDS = ((478, 479, 480), (498, 499, 500), (507, 586, 587))      # three rows of boards, each three squares long
BED = (36, 48, 3, 3)      # its headboard on the right
LOGS, KEG, SACK, JAR, PLANT = (12, 14, 1, 1), (5, 14, 1, 1), (4, 14, 1, 1), (5, 15, 1, 1), (18, 55, 2, 3)
FOOD, TABLE, TABLE_LAMP, STOOL = (5, 35, 2, 2), (11, 49, 3, 3), (30, 54, 4, 2), (12, 53, 1, 2)


class Room(House):
    def __init__(s, D, x, z, w, hh, phase): super().__init__(D, x, z, w, hh); s.phase = phase
    def floor(s, x, z): return BOARDS[(z - s.phase[1]) % 3][(x - s.phase[0]) % 3]
    def boards(s, *rects):
        for x, z, w, hh in rects:
            for j in range(z, z + hh):
                for i in range(x, x + w): s.art[0][j, i] = s.floor(i, j); s.ground[j, i] = (0, 0)
    def walls(s, piece, x, z):
        """a stretch of wall and what is built into it"""
        a, b, w, hh = piece; s.art[0][z:z + hh, x:x + w] = s.D.lay[0][b:b + hh, a:a + w, 0]
    def light(s, *pieces):
        """pieces of the light layer: source square, size, place"""
        for a, b, w, hh, x, z in pieces: s.glow((a, b, w, hh), x, z)
    def turned(s, piece, x, z):
        """a piece the other way round, solid where the piece is"""
        a, b, w, hh = piece
        for j in range(hh):
            for i in range(w):
                m = int(s.D.lay[2][b + j, a + i, 0])
                if m != s.D.blank[2]: s.art[2][z + j, x + w - 1 - i] = m | 4096; s.ground[z + j, x + w - 1 - i] = (0, 0) if s.D.lay[0][b + j, a + i, 1] == 0 else (WALL, 0)
    def clear(s, x, z, w, hh):
        """nothing standing here, whatever the source room had"""
        s.ground[z:z + hh, x:x + w] = 0


def refuge(D):
    """Three beds for whoever the snow catches, a pot on the fire, and one table."""
    s = Room(D, 25, 46, 17, 12, (2, 0)); s.boards((2, 3, 13, 7)); s.walls((27, 50, 13, 7), 2, 4); s.boards((3, 3, 5, 2)); s.clear(2, 3, 13, 8)
    s.walls((12, 44, 7, 3), 7, 0); s.boards((9, 11, 2, 1)); s.ground[11, 9:11] = (1, 0)
    for corner in ((27, 49, 2, 2, 2, 3), (39, 49, 1, 2, 14, 3)): s.put(corner[:4], *corner[4:], block=False)
    s.put((12, 45, 8, 4), 7, 1); s.turned(BED, 2, 3); s.turned(BED, 2, 6); s.put((35, 53, 5, 4), 10, 7); s.put(TABLE_LAMP, 5, 8)
    s.light((12, 45, 7, 4, 7, 1), (28, 47, 5, 3, 3, 1), (36, 47, 3, 3, 11, 1), (39, 51, 3, 3, 14, 5), (30, 53, 4, 3, 5, 7), (7, 56, 2, 3, 9, 9))
    return s, dict(door=(9, 11), who=[(6, 4), (11, 6)])


COUNTER = (26, 15, 4, 3)


def storehouse(D):
    """A cave with a wooden front: no fire, for the cold keeps the stores. They stand in rows, and a clerk counts them at the counter."""
    s = Room(D, 20, 3, 12, 19, (2, 11)); s.put((20, 3, 12, 11), 0, 0)
    for z in range(1, 10):                                            # what the shopkeeper of Imil had in his cave
        for x in range(12):
            if (4 <= x <= 7 and z <= 5) or (3 <= x <= 8 and z >= 4) or (x in (2, 9) and 5 <= z <= 9): s.art[2][z, x] = D.blank[2]
    s.art[0][1:5, 5] = s.art[0][1:5, 4]; s.art[0][1:5, 6] = s.art[0][1:5, 7]
    s.clear(3, 5, 6, 5); s.clear(2, 9, 8, 2); s.deeper(5, 4); s.phase = (2, 15); s.boards((2, 15, 8, 6)); s.clear(2, 11, 8, 11); s.clear(3, 21, 7, 1)
    for z, row in ((6, (4, 5, 7)), (8, (3, 4, 6, 7, 8)), (10, (3, 4, 5, 7, 8)), (12, (3, 4, 6, 7, 8))):
        for x in row: s.put(SACK if (x * 3 + z) % 4 == 0 else KEG, x, z)
    s.put(COUNTER, 6, 16); s.put(FOOD, 2, 16); s.put(JAR, 9, 20); s.put(KEG, 2, 19); s.put(SACK, 2, 20); s.put(KEG, 8, 20)
    s.solid((2, 16), (3, 16), (2, 17), (3, 17), *((x, z) for z in (16, 17) for x in (6, 7)), *((x, 18) for x in range(6, 10)), (8, 17), (9, 17)); s.light((24, 19, 2, 3, 4, 20))
    return s, dict(door=(4, 22), who=[(5, 16)], crates=[(5, 9), (5, 11)])


def home(D):
    """One old man, one bed, and more wood than he can burn."""
    s = Room(D, 3, 26, 11, 13, (2, 0)); s.boards((2, 3, 7, 8)); s.clear(2, 3, 7, 9)
    s.put((5, 29, 7, 2), 2, 3); s.put((8, 27, 1, 2), 5, 1, block=False)
    s.put(BED, 6, 4); s.put((11, 27, 2, 2), 8, 1, block=False)
    for x, z in ((2, 5), (2, 6), (2, 7), (2, 8), (3, 5), (2, 4), (8, 9), (8, 10)): s.put(LOGS, x, z)
    s.put((7, 32, 3, 3), 3, 7); s.put(SACK, 3, 10); s.put(JAR, 7, 10)
    s.light((6, 27, 4, 3, 3, 1), (10, 26, 4, 4, 7, 0), (3, 31, 3, 5, 0, 5), (11, 31, 3, 5, 8, 5), (8, 36, 2, 3, 5, 10))
    return s, dict(door=(5, 12), who=[(6, 9)])


ROOMS = {'refuge': refuge, 'storehouse': storehouse, 'home': home}
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--write', action='store_true'); ap.add_argument('--sheet'); a = ap.parse_args(); D = Donor(0x36, 2); ims = []
    for n, make in ROOMS.items():
        s, at = make(D); finish(s, (20, 14)); at = {k: [s.spot(x * 16 + 8, z * 16 + 8) for x, z in v] if isinstance(v, list) else s.spot(v[0] * 16 + 16, v[1] * 16 + 8) for k, v in at.items()}
        shut = [k for k, v in at.items() for p in (v if isinstance(v, list) else [v]) if (p[0] // 16, p[1] // 16) not in s.seen]; print(n, (s.W, s.H), 'room at', s.off, at, 'BLOCKED ' + ','.join(shut) if shut else '')
        if a.write: write(s, 'northroad' + n, None)
        if a.sheet:
            im = picture(s); d = ImageDraw.Draw(im)
            for x, z in s.seen: d.point((x * 16 + 8, z * 16 + 8), fill=(0, 255, 0))
            for v in at.values():
                for p in v if isinstance(v, list) else [v]: d.ellipse((p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3), outline=(255, 0, 255))
            ims.append(im)
    if ims:
        o = Image.new('RGB', (sum(i.width for i in ims), max(i.height for i in ims))); x = 0
        for i in ims: o.paste(i, (x, 0)); x += i.width
        o.resize((o.width * 2, o.height * 2), 0).save(a.sheet)
