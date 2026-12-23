#!/usr/bin/env python3
"""Rooms of our own from the Lost Age's: a shell of walls, turned if we like, and furniture set down where we want it.

All positions are squares of the source map, so a piece keeps the address it had.
"""
import sys
import numpy as np
from tla_import import Place, ROOT

sys.path.insert(0, str(ROOT / 'tools/qa/collision'))
import terrain, viewer
WALL, SUN = 255, 12
_LOOK = None


def _raster(shape):
    global _LOOK
    if _LOOK is None:
        _LOOK = viewer.Project(str(ROOT)).terrain_tables()
    return np.array(terrain.raster(tuple(shape), _LOOK)).reshape(16, 16)


def turned(shape, seen={}):
    """The slope that is this one seen in a mirror."""
    if shape not in seen:
        want, a = _raster(shape)[:, ::-1], shape[1:]
        options = [(k, *v) for k in range(16) for v in {a, (a[1], a[0], a[2]), (a[1], a[2], a[0]), (a[2], a[1], a[0]), (a[0], a[2], a[1]), (a[2], a[0], a[1])}]
        seen[shape] = min(options, key=lambda o: (np.abs(_raster(o) - want).sum(), o != shape))
    return seen[shape]


class Room(Place):
    def __init__(self, n, x, z, w, h, colour=None, sun=(SUN,)):
        super().__init__(n, x, z, w, h)
        self.x, self.z, self.flipped = x, z, False
        # What an empty square is differs from map to map: the commonest one in the light layer.
        light = Place(n, 0, 0, 64, 64).art[1]
        blank = self.blank = int(np.bincount(light.ravel()).argmax())
        for i, j in np.ndindex(h, w):
            if any(e and e >> 12 in sun for e in self.metatiles[int(self.art[1][i, j])]):
                self.art[1][i, j] = blank                   # no daylight below
        self.event[(self.event > 0) & (self.event < 242)] = 0
        empty = [m in ((0, 0, 0, 0), self.metatiles[blank]) for m in self.metatiles]
        for i, j in np.ndindex(h, w):
            if all(empty[int(a[i, j])] for a in self.art):
                self.event[i, j] = WALL
        if colour:
            self.colours = np.array([[colour(r, k, c) for k, c in enumerate(row)] for r, row in enumerate(self.colours)])

    def clear(self, x, z, w, h, light=False):
        x, z = x - self.x, z - self.z
        for i, j in np.ndindex(h, w):
            if self.metatiles[int(self.art[2][z + i, x + j])] not in ((0, 0, 0, 0), self.metatiles[self.blank]):
                self.art[2][z + i, x + j] = self.blank
                self.event[z + i, x + j] = 0
                self.shape[z + i, x + j] = self.level(0)
            if light:
                self.art[1][z + i, x + j] = self.blank

    def put(self, x, z, w, h, to_x, to_z, light=False, whole={}):
        f = whole.setdefault(self.n, Place(self.n, 0, 0, 64, 64)) if self.n not in whole else whole[self.n]
        for j, i in np.ndindex(h, w):
            a, b, m = to_z + j - self.z, to_x + i - self.x, int(f.art[2][z + j, x + i])
            if f.metatiles[m] not in ((0, 0, 0, 0), self.metatiles[self.blank]):
                self.art[2][a, b] = m
                self.shape[a, b] = f.shape[z + j, x + i]
                e = int(f.event[z + j, x + i])
                self.event[a, b] = e if e > 241 else 0
            if light and any(e >> 12 == 13 for e in f.metatiles[int(f.art[1][z + j, x + i])]):
                self.art[1][a, b] = f.art[1][z + j, x + i]

    def door(self, n, *squares):
        for x, z in squares:
            self.event[z - self.z, x - self.x] = n
            self.shape[z - self.z, x - self.x] = self.level(0)

    def flip(self):
        self.flipped = True
        for l in range(3):
            a = self.art[l][:, ::-1].copy()
            for i, j in np.ndindex(a.shape):
                m = self.metatiles[int(a[i, j])]
                a[i, j] = self.metatile(m if m == self.metatiles[self.blank] else tuple(e ^ 1024 for e in (m[1], m[0], m[3], m[2])))
            self.art[l] = a
        self.event = self.event[:, ::-1].copy()
        s = self.shape[:, ::-1].copy()
        for k in np.unique(s):
            t = turned(self.shapes[int(k)])
            if t not in self.shapes:
                self.shapes.append(t)
            s[self.shape[:, ::-1] == k] = self.shapes.index(t)
        self.shape = s

    def solid(self):
        """Nobody climbs on the tables, the beds or the hearth."""
        for i, j in np.ndindex(self.event.shape):
            if self.event[i, j] == 0 and _raster(self.shapes[int(self.shape[i, j])]).max() > 0:
                self.event[i, j] = WALL
                self.shape[i, j] = self.level(0)

    def look(self, n, *squares):
        """Something to examine that cannot be walked on. After `flip` and `solid`; still in source squares."""
        for x, z in squares:
            x = self.w - 1 - (x - self.x) if self.flipped else x - self.x
            self.event[z - self.z, x], self.shape[z - self.z, x] = n, self.level(16)

    def spot(self, px, pz):
        """A pixel position of the source, here."""
        x = px - self.x * 16
        return (self.w * 16 - x if self.flipped else x), pz - self.z * 16
