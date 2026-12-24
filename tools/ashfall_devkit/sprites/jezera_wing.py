#!/usr/bin/env python3
"""Jezera's left wing as wide as her right (the author, 24 December 2026, with the wing circled). Standing and seen from the front, her right wing spread sixteen
pixels from the shoulder and her left only twelve. The left is drawn out to sixteen behind her hair, which gives its edge the right wing's slope. Safe to run twice."""
from pathlib import Path
import numpy as np
from PIL import Image
F = Path(__file__).resolve().parents[3] / 'games/tbs/src/graphics/monster/jezera.png'
WING, OLD, NEW, ROOT = (45, 38, 217, 218), 11, 7, 23


def widen(a):
    if (a[:, NEW:OLD] > 0)[4:38].any(): return a
    b = a.copy()
    for z in range(4, 38):
        run = {}
        for x in range(OLD, ROOT):
            v = int(a[z, x])
            if v and v not in WING or not v and run and z < 22: break
            if v: run[x] = v
        for x in run: b[z, x] = 0
        free = lambda x: x in run or a[z, x] == 0
        for n in range(NEW, ROOT):
            v = run.get(OLD + int(round((n - NEW) * (ROOT - OLD) / (ROOT - NEW))))
            if v and free(n): b[z, n] = v
    return b


if __name__ == '__main__':
    i = Image.open(F); a = np.array(i)
    for f in (0, 2, 4): a[f * 64:f * 64 + 64] = widen(a[f * 64:f * 64 + 64])
    o = Image.fromarray(a, 'P'); o.putpalette(i.getpalette()); o.save(F)
