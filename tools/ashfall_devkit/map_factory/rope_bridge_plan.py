#!/usr/bin/env python3
"""The rope bridge at the end of the Cascade Grotto, the plan: a ledge, the drop, the bridge, and the ledge on the other side."""
import numpy as np
import grotto_plan as G
from grotto_plan import VOID, WALL, FLOOR, PIT, WATER

W, H = 34, 44
FALLS = {}
SCENERY = [(5, 4, 23), (26, 4, 23)]
MOUTHS = {'out': (21, 7)}
COMES_OUT, CHESTS = {}, []
BRIDGE = (15, 12, 28)                       # its left square, the row of its far posts, the row of its near ones; it is walked on the two squares in the middle
WAY_IN = (16, 41)
STONES = [(10, 31), (24, 33), (12, 9), (23, 12), (9, 31), (23, 34), (12, 35), (22, 31), (6, 12), (28, 11), (10, 34)]
CRYSTALS = [(9, 34), (24, 30), (10, 11), (24, 9), (13, 35), (11, 30), (25, 31), (20, 35), (22, 34), (11, 34), (9, 10), (22, 9)]


def plan():
    G.W, G.H = W, H; m = np.zeros((H, W), bool); box = lambda x0, z0, x1, z1, v=1: m.__setitem__((slice(z0, z1), slice(x0, x1)), v); disc = G.disc
    box(4, 9, 30, 14); disc(m, 9, 9, 4, 2); disc(m, 21, 9, 5, 2); disc(m, 16.5, 13, 5, 2); disc(m, 25, 13, 3, 2)
    box(9, 29, 25, 35); disc(m, 11, 32, 4, 3.6); disc(m, 23, 32, 3.8, 3.8); disc(m, 16.5, 35, 5, 3); box(15, 28, 19, 30); box(15, 36, 18, 44)
    from scipy.ndimage import binary_opening
    n = binary_opening(np.pad(m, ((0, 3), (0, 0)), mode='edge'), np.ones((3, 3)))[:H]; n[15:28] = 0; return n


def kinds():
    from scipy.ndimage import binary_dilation
    m = plan(); t = np.where(m, FLOOR, VOID); pit = np.zeros((H, W), bool); pit[13:24, 4:30] = 1; t[pit & ~m] = PIT; t[binary_dilation(m, np.ones((3, 3))) & (t == PIT)] = WALL
    for z, x in np.ndindex(H - 3, W):
        if t[z, x] == VOID and m[z + 1:z + 4, x].any() and z < 12: t[z, x] = WALL
    t[binary_dilation(m, np.ones((3, 3))) & (t == VOID)] = WALL; return m, t
