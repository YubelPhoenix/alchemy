#!/usr/bin/env python3
"""The last picture of the game: a cliff in Weyard at sunrise, and Venus Lighthouse lit a long way behind it (docs/nereth-places-and-story.md, "Into The Lost Age"). The
cliffs, hills and sky of map 166 in the first light; the tower is the world map's own. `lighthouse_cliff.py [--png OUT.png] [--write]`"""
import os
import numpy as np
from PIL import Image
import glass_cave as V
from cinderpost import art
from lava_altar import main

W, H = 24, 22
X0 = 26                                                               # where it begins on map 166
MARKS = ((13, 9), (16, 9), (11, 11), (18, 11), (13, 13), (16, 13))    # the six old marks; flat ground covers them
TOWER = (118, 168)                                                    # its foot, behind the edge


def tower():
    return np.array(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pieces', 'venus_far.png')).convert('RGBA'))


def compose():
    a = art(166, (X0, 0, X0 + W, H), (0, 1, 2)).copy(); low = a.copy(); Z, X = np.mgrid[:H * 16, :W * 16]
    r, g, b = (low[..., i].astype(int) for i in range(3))
    clean = low[14 * 16 - 8:14 * 16 + 8, 14 * 16 + 16:14 * 16 + 32].copy()
    for x, z in MARKS: low[z * 16 - 4:z * 16 + 20, x * 16 - 6:x * 16 + 22] = np.tile(clean, (2, 2, 1))[:24, :28]
    land = np.zeros((H * 16, W * 16), bool)                           # the yellow ground and its rock hide what is behind
    for x in range(W * 16):
        c = np.nonzero((r[:, x] > b[:, x] + 60) & (r[:, x] > 90) & (Z[:, x] > 118) & (r[:, x] > g[:, x] - 8) & (g[:, x] < r[:, x] + 1))[0]
        if len(c): land[c[0]:, x] = True
    # first light: dark above, warm along the hills
    stops = np.array([0, 60, 92, 112, 128, 146]); cols = np.array([(56, 56, 120), (96, 72, 144), (168, 96, 144), (232, 136, 120), (248, 184, 120), (248, 208, 136)], float)
    bayer = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16., (H * 4, W * 4)); q = np.clip((Z + bayer * 7) // 7 * 7, 0, 146)
    sky = ~land & (Z < 128); dawn = np.stack([np.interp(q, stops, cols[:, i]) for i in range(3)], -1)
    hills = ~land & (Z >= 128); lum = low[..., :3].astype(float) @ np.array([.3, .59, .11]) / 255
    out = low[..., :3].astype(float); out[sky] = dawn[sky]
    near = np.clip((Z - 128) / 44., 0, 1)[..., None]; hill = np.array([248, 196, 144.]) * (1 - near) + np.array([112, 88, 120.]) * near; out[hills] = (hill * (.42 + .70 * lum[..., None]))[hills]
    out[land] = (low[..., :3] * np.array([.90, .70, .72]))[land]
    t = tower(); y, x = TOWER[1] - t.shape[0], TOWER[0] - t.shape[1] // 2; box = out[y:y + t.shape[0], x:x + t.shape[1]]; on = (t[..., 3] > 0) & ~land[y:y + t.shape[0], x:x + t.shape[1]]
    box[on] = (t[..., :3] * np.array([.62, .50, .60]) + np.array([40, 26, 34]))[on]
    lamp = np.hypot(X - TOWER[0] + .5, (Z - y - 1)); free = ~land
    for R, c, k in ((26, (248, 200, 120), .35), (17, (248, 216, 128), .55), (10, (248, 232, 152), .85), (5.5, (248, 248, 216), 1)):
        m = free & (lamp + bayer * 2 < R) & ((lamp < 10.5) | (Z < y + 12)); out[m] = out[m] * (1 - k) + np.array(c) * k
    low[..., :3] = np.clip(out, 0, 248).astype(np.uint8) & 248; low[..., 3] = 255
    ev = np.full((H, W), 255); ev[9:14, 11:20] = 0
    return low, np.zeros_like(low), ev


if __name__ == '__main__': main(compose, 'fab_lighthouse_cliff', 'Field_FabLighthouseCliff', __doc__, W, H)
