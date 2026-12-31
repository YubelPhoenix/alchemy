#!/usr/bin/env python3
"""The Sepulcher of Kings, lower floor: the first ones. Nobody built here; they were carried into a cave of black rock and laid along its walls, and a rift in the ground runs across it. Two old bridges
still hold. The counterweight opens the way to the first king and the gallery beside him; the court in the east is the only place with a laid floor. People, seals and the weight stand where they always
stood. `first_kings.py [--png OUT.png] [--draft [--open]] [--write]`"""
import numpy as np
from scipy.ndimage import distance_transform_edt
import cinderpost as C
import deepberth as D
import glass_cave as V
import last_quays as L
import old_hall as O
import stone_halls as S
from cinderpost import ROCK, art, recolour, over, far

W, H = 64, 40
ROOMS = ((4, 18.6, 27, 34.4, 3), (24, 19.6, 43, 34, 4), (19.2, 32, 22.8, 42, .8), (5.4, 6.6, 20.4, 13.3, 2), (12.4, 11, 15.6, 21, .5), (38.8, 11, 42.2, 22, .7), (24, 6.8, 46, 13, 2), (44, 8.7, 51, 12.3, .8), (48.6, 5.4, 61.4, 19.6, 3), (18, 8.7, 26, 12.3, .5))
RIFT = ((2, 28.2), (9, 27.4), (15, 26.6), (22, 27.6), (29, 26.6), (36, 27.8), (46, 27))
BRIDGES = ((8, 24, 30), (33, 23, 31))                                 # x, from z, to z; two squares wide


def cold(h, l, s): return (.56, min(.8, l * .86), .17) if l > .04 else (0, 0, 0)
def tombstone(h, l, s): return (.10, l * .80 + .03, .08)
def slab(h, l, s): return (.10, min(.8, l * .86), .12)


class Cave(S.Hall):
    def __init__(s, m, low, up):
        s.W, s.H = W, H; s.low = low; s.high = np.zeros_like(low); s.ev = np.where(up.reshape(H, 16, W, 16).mean((1, 3)) > .42, 255, 0); s.f = s.ev == 0; s.shape = {}; s.stuff = []; s.up = up


def build(open_):
    D.W, D.H = W, H
    noise = V.noises(W, H, 9); m = V.rooms(W, H, ROOMS, noise, .24); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32
    whole = m.copy()
    if 'b' not in open_: m &= ~((X > 11) & (X < 17) & (Z >= 14) & (Z < 17))
    if 'g' not in open_: m &= ~((X >= 21) & (X < 24) & (Z > 6) & (Z < 14))
    ways = (((21, 40), (21, 33), (13, 31.6), (9, 30.5), (9, 23), (14, 21.5), (14, 11), (12, 10)), ((21, 33), (30, 31.8), (34, 30.6), (34, 23), (40.6, 20.4), (40.6, 11), (47, 10.6), (55, 11)))
    a, b = noise(8), noise(22); n1 = noise(14); low, up = V.cave(W, H, m, np.zeros_like(m), ways, V.noises(W, H, 31)); low = recolour(low, cold); low[..., 3] = 255
    gulf = (far(X, Z, (RIFT,)) + a * .16 + b * .14 < 1.55) & m; brick = O.tiled(recolour(art(265, (4, 12, 6, 14)), slab), H, W); laid = np.zeros_like(m)
    for x, z0, z1 in BRIDGES: laid |= (X >= x + .06) & (X < x + 1.94) & (Z >= z0) & (Z < z1)
    stump = (X >= 20) & (X < 22) & (((Z > 24) & (Z < 26.5 + n1 * .3)) | ((Z > 28.3 + n1 * .3) & (Z < 30))); rim = gulf & ~laid & ~stump
    court = m & (X > 49.6 + n1 * .25) & (X < 60.6 - n1 * .2) & (Z > 7 + a * .2) & (Z < 18.6); O.floor(low, court, V.noises(W, H, 12), slab, .5)
    plug = whole & ~m & (X < 18); rows = recolour(np.concatenate([art(183, (10, z, 12, z + 1), S.ALL) for z in (2, 3, 4)]), slab); rows[rows[..., :3].max(-1) < 40] = (24, 20, 20, 255); t = np.zeros_like(low); t[14 * 16:17 * 16] = np.tile(rows, (1, W // 2, 1)); low[plug] = t[plug]      # the wall they built across it
    k = laid | (stump & (gulf | (distance_transform_edt(~gulf) < 14))); low[k] = brick[k]; e = k & (distance_transform_edt(k) < 2); low[e, :3] = (low[e, :3] * .5).astype(np.uint8) & 248
    void = rim; stands = np.zeros_like(m); stands[:-1] = void[1:] & ~void[:-1]; dep = np.zeros(m.shape, int)
    for y in range(1, H * 16): dep[y] = np.where(void[y], dep[y - 1] + 1, 0)
    rock = C.cliff(W * 16, H * 16); rock = recolour(rock, cold); low[void, :3] = (4, 8, 12); w = void & (dep <= 34); y, x = np.nonzero(w); f = np.ceil(np.clip(1.0 - dep[w] / 34, .08, 1) * 4) / 4; low[y, x, :3] = (rock[dep[w] % 64, x, :3] * f[:, None]).astype(np.uint8) & 248; lip = void & (dep <= 2); low[lip, :3] = (120, 144, 152)
    h = Cave(m, low, up); h.ev[(void.reshape(H, 16, W, 16).mean((1, 3)) > .30) & (h.ev == 0)] = 255
    for x, z0, z1 in BRIDGES: h.ev[z0:z1, x:x + 2] = 0
    tomb = recolour(S.palace(*S.TOMB), tombstone); named = {(26, 10): 52, (34, 10): 53, (42, 10): 54, (6, 33): 55}
    for x, z in ((26, 10), (30, 10), (34, 10), (38, 10), (42, 10), (6, 33), (17, 22), (22, 22), (29, 23), (37, 23), (12, 33), (26, 33), (38, 33), (17, 10), (50, 11), (59, 11)):
        if (h.ev[z - 2:z + 1, x:x + 2] == 0).all(): h.stand(x, z, tomb, 2, 3, named.get((x, z), 255))
        else: print('no room for a tomb', x, z)
    post = O.post(slab); sun = O.sun(slab); h.flat(54, 9, sun); mark = np.zeros((48, 48, 4), np.uint8); q, p = np.mgrid[:48, :48]; r = np.maximum(abs(p - 23.5), abs(q - 23.5)); mark[r < 23] = (40, 72, 80, 255); mark[r < 21] = (96, 136, 144, 255); mark[r < 19] = (24, 48, 56, 255); mark[(r < 13) & (r > 11)] = (96, 136, 144, 255)
    for x in (51, 59): h.flat(x - 1, 14, mark)
    for x, z in ((52, 8), (58, 8), (53, 18), (57, 18)): h.stand(x, z, post, 1)
    bed, vase, lamp, urn = (S.palace(*t) for t in (S.BED, S.VASE, S.LAMP, S.URN)); h.stand(6, 10, bed, 3, 3); h.stand(9, 9, S.palace(*S.BARREL)); h.stand(9, 12, vase)
    for x, z in ((25, 12), (33, 12), (45, 9), (41, 32), (8, 33), (24, 22), (35, 23)): h.stand(x, z, recolour(urn, tombstone)) if h.ev[z, x] == 0 else print('no urn', x, z)
    for x, z in ((54.5, 3.6), (12, 4.6), (34, 4.8)): h.flat(x, z, lamp)
    for k_, x, z in (('stack', 5, 23), ('one', 18, 31), ('two', 29, 31), ('one', 24, 24), ('stack', 41, 30), ('one', 11, 24), ('two', 39, 24), ('one', 44, 12), ('one', 15, 24), ('stack', 24, 30), ('one', 49, 17)):
        q = art(213, (*ROCK[k_], ROCK[k_][0] + 1, ROCK[k_][1] + 1), (0, 1)); r_, g_, b_ = (q[..., i].astype(int) for i in range(3)); q = q.copy(); q[~(r_ > b_ + 24)] = 0; q = recolour(q, lambda a, l, s: (.53, min(.8, l * .82), .16))
        if h.ev[z, x] == 0: h.stand(x, z, q)
        else: print('no rock', x, z)
    h.ev[39] = 255; h.ev[39, 20:22] = 1; return h


if __name__ == '__main__': S.main(build, 'fab_sepulcher_f2', 'Field_FabSepulcherF2', __doc__, 1430, {'Sepulcher_OpenBurial': ('b', (10, 11, 8, 8)), 'Sepulcher_OpenGallery': ('g', (18, 4, 9, 12))}, 'sepulcher_inner.inc', (20, 36))
