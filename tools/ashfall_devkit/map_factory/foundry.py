#!/usr/bin/env python3
"""The Mirror-Foundry, drawn over foundry_plan.py: every cell of the plan is three squares by three. Our own place, from pieces of the Lost Age: the blue stone and grey floor of map 196, the
pipes of map 259. `foundry.py --png OUT.png [--write]`
Two pictures of it are kept on the map, and scene/foundry.c copies the whole of one over it as the lamp is lit and put out: with the lamp the floor shows and the mirrors blaze; without it
everything is dark but the pipes that lie under the floor."""
import argparse
import numpy as np
from PIL import Image
import deepberth as D
import foundry_plan as P

G = P.cells(P.PLAN); CW, CH = 13, 11; W, H = CW * 3, CH * 3; C = 48
art, recolour, over = D.art, D.recolour, D.over
OPEN = '.ECXGD'


def stone(h, l, s): return (.62, l * .62, .20) if h > .45 else (.07, l * .5, .25)
def iron(h, l, s): return (.08, .05 + l * .52, .10)
def copper(h, l, s): return (.055, .04 + l * .62, .50)
def ember(h, l, s): return (.055 + .05 * l, .22 + l * .62, .95)


def brick():
    a = art(196, (15, 11, 17, 13)); b = art(196, (3, 16, 6, 17)); w = np.concatenate([np.concatenate([a, a[:, :16]], 1), b[:, :48]], 0); w = recolour(w, stone); w[..., 3] = 255; return w


def floor(x, z):
    a = art(196, (16, 16, 18, 18)); a = np.tile(a, (3, 3, 1)); return recolour(a[(z % 2) * 16:(z % 2) * 16 + C, (x % 2) * 16:(x % 2) * 16 + C], iron)


def pipes(x, z):
    """the pipe under this cell: from its middle to every neighbour that has one"""
    has = lambda a, b: G.get((a, b), '#') in '.ECXG'
    o = np.zeros((C, C, 4), np.uint8); up, down, left, right = has(x, z - 1), has(x, z + 1), has(x - 1, z), has(x + 1, z); v = art(259, (11, 18, 12, 19)); h = art(259, (14, 25, 15, 26)); g = G[x, z]
    if g == 'E': down = True
    if up or down:
        for k in range(3):
            if k == 0 and up or k == 2 and down or k == 1: o[k * 16:k * 16 + 16, 16:32] = v
    if left or right:
        for k in range(3):
            if k == 0 and left or k == 2 and right or k == 1 and not (up or down): o[16:32, k * 16:k * 16 + 16] = h
    bend = {(1, 0, 0, 1): (11, 25), (1, 0, 1, 0): (18, 23), (0, 1, 0, 1): (5, 10), (0, 1, 1, 0): (26, 12)}.get((up, down, left, right))
    if bend: o[16:32, 16:32] = art(259, (bend[0], bend[1], bend[0] + 1, bend[1] + 1))
    m = o[..., 3] > 0; c = o[..., :3].astype(int); sea = m & (c[..., 2] > c[..., 0] + 24); o[sea] = 0; return o                       # and none of the floor it lay on


def panel(a, x0, y0, h, lit):
    """a tall mirror on its stand, seen from the front"""
    glass, edge, frame, dark = ((255, 248, 216), (255, 255, 248), (232, 184, 96), (128, 80, 40)) if lit else ((72, 88, 136), (136, 152, 200), (96, 72, 56), (48, 32, 32))
    a[y0:y0 + h, x0:x0 + 12, :3] = frame; a[y0 + 2:y0 + h - 2, x0 + 2:x0 + 10, :3] = glass
    for k in range(3, h - 4): 
        q = x0 + 2 + (k * 5 // 6) % 8
        if (k // 7) % 2: a[y0 + k, q, :3] = edge
    a[y0 + h:y0 + h + 3, x0 + 1:x0 + 11, :3] = dark; a[y0:y0 + h, x0 + 11, :3] = dark


def glare(a):
    """the lamp's light come back off the mirrors"""
    Z, X = np.mgrid[:C, :C] - 23.5; k = np.maximum(0, 1 - np.minimum(np.abs(X), np.abs(Z)) / 9 * 1 - np.hypot(X, Z) / 60); k = np.maximum(k, np.clip(1.25 - np.hypot(X, Z) / 17, 0, 1)); k = np.round(k * 4) / 4; f = a[..., :3].astype(float); a[..., :3] = (f * (1 - k[..., None] * .92) + np.array((255, 244, 200)) * k[..., None] * .92).clip(0, 248).astype(int) & 248


def dais(a):
    b = np.zeros((C, C, 4), np.uint8); f = np.tile(recolour(art(196, (16, 16, 18, 18)), lambda h, l, s: (.62, l * .42, .16)), (2, 2, 1))[:C, :C]; b[10:44, 7:41] = f[10:44, 7:41]; b[40:46, 7:41, :3] = (40, 40, 56); b[10:46, 7:41, 3] = 255; b[10:12, 7:41, :3] = (136, 144, 168); a[b[..., 3] > 0] = b[b[..., 3] > 0]


def night(a, warm=None):
    f = a[..., :3].astype(float); g = f @ (.3, .59, .11); d = np.stack([g * .20 + 6, g * .22 + 8, g * .34 + 16], -1)
    if warm is not None: d += warm[..., None] * (np.array((150, 74, 20)) * (g[..., None] / 150 + .25))
    a[..., :3] = d.clip(0, 248).astype(int) // 8 * 8


def compose(lit):
    low = np.zeros((H * 16, W * 16, 4), np.uint8); low[..., 3] = 255; low[..., :3] = (8, 8, 16); cell = lambda x, z: low[z * C:z * C + C, x * C:x * C + C]; hollow = lambda x, z: G.get((x, z), '#') != '#'; B = brick(); glow = np.zeros((H * 16, W * 16)); hot = np.zeros_like(low); from_ = []
    for (x, z), c in G.items():
        a = cell(x, z)
        if c == '#':
            if hollow(x, z + 1): a[:] = B
            continue
        if c == 'X': a[:] = B; b = recolour(art(196, (14, 13, 17, 15)), stone); a[16:48, :48] = b; continue
        a[:] = floor(x, z)
        if not hollow(x, z - 1): a[:6, :, :3] = (a[:6, :, :3] * .55).astype(np.uint8)
        if c == 'S': dais(a); continue
        if c == 'D':                                                       # the floor has sunk; plates lie across it
            rng = np.random.default_rng(x * 31 + z); a[..., :3] = (a[..., :3] * .62).astype(np.uint8)
            for _ in range(5): p, q = rng.integers(3, 40, 2); a[q:q + 2, p:p + rng.integers(4, 9), :3] = (24, 24, 32)
            continue
        p = recolour(pipes(x, z), copper); m = p[..., 3] > 0; e = np.pad(m, 1)[2:, 1:-1] | np.pad(m, 1)[:-2, 1:-1] | np.pad(m, 1)[1:-1, 2:] | np.pad(m, 1)[1:-1, :-2]; a[e & ~m, :3] = (32, 32, 40); a[m] = p[m]
        q = recolour(pipes(x, z), ember); hot[z * C:z * C + C, x * C:x * C + C][m] = q[m]
    from scipy.ndimage import distance_transform_edt
    on = hot[..., 3] > 0; far = distance_transform_edt(~on); warm = np.round(np.clip(1 - far / 15, 0, 1) * 4) / 4 * .8
    if not lit:
        keep = low.copy(); night(low, warm); low[on] = hot[on]
        for (x, z), c in G.items():
            if c == 'D': cell(x, z)[..., :3] = (0, 0, 8)
    for (x, z), c in G.items():                                              # what stands: the sides of the walls, the mirrors
        a = cell(x, z)
        if c == 'G':
            across = hollow(x - 1, z) and hollow(x + 1, z)
            if lit: glare(a)
            if across:
                if z: b = cell(x, z - 1); panel(b, 5, 10, 30, lit); panel(b, 31, 10, 30, lit)
            else: panel(a, 1, 4, 32, lit); panel(a, 35, 4, 32, lit)
        if c != '#':
            for dx, x0 in ((-1, 0), (1, 45)):
                if not hollow(x + dx, z) and c != 'X': a[:, x0:x0 + 3, :3] = (24, 24, 40) if lit else (8, 8, 16)
            if not hollow(x, z + 1) and c != 'E': a[45:, :, :3] = (24, 24, 40) if lit else (8, 8, 16)
    low[..., 3] = 255; return low


def events(lit):
    ev = np.full((H, W), 255)
    for (x, z), c in G.items():
        q = np.s_[z * 3:z * 3 + 3, x * 3:x * 3 + 3]
        if c in '.EC' or c == 'G' and not lit or c == 'D' and lit: ev[q] = 0
        elif c == 'G': ev[q] = 51
        elif c == 'D': ev[q] = 52
        elif c == 'S': ev[q] = 50
        if c == 'C': ev[z * 3 + 1, x * 3 + 1] = 100
        if c == 'E': ev[z * 3 + 2, x * 3:x * 3 + 3] = 1
        if c == 'X': ev[z * 3 + 2, x * 3 + 1] = 2
    return ev


CHEST = next((x * 3 + 1, z * 3 + 1) for (x, z), c in G.items() if c == 'C'); STANDS = [(x, z) for (x, z), c in G.items() if c == 'S']


def write():
    from tla_import import MAPS
    from tla_pieces import Canvas, pack
    a, b = compose(True), compose(False); D.W, D.H = 2 * W, 2 * H; night_ = np.zeros_like(a); night_[..., 3] = 255; whole = np.concatenate([np.concatenate([a, night_], 1), np.concatenate([a, b], 1)], 0); grid = D.tiles(whole, np.zeros_like(whole), 13)[0]; c = Canvas(2 * W, 2 * H); c.event = np.concatenate([np.concatenate([events(True), np.full((H, W), 255)], 1), np.concatenate([events(True), events(False)], 1)], 0); c.tiles = grid if isinstance(grid, list) else [grid, np.full_like(grid, None)]
    print(pack(c, 'fab_foundry', 'Field_FabFoundry', 'Our own foundry, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/foundry.py', (D.Mixed, D.source(196)), recolour=lambda key, n, v: list(v), seen=(W, H)))
    q = MAPS / 'fab_foundry/map.s'; q.write_text(q.read_text().replace('\ttreasure_spots_end', f'\ttreasure_spot {CHEST[0]}, {CHEST[1]}, 100\n\ttreasure_spots_end', 1))


if __name__ == '__main__':
    D.W, D.H = W, H; p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--write', action='store_true'); a = p.parse_args(); print('stands', STANDS, 'chest', CHEST)
    if a.write: write(); raise SystemExit
    o = Image.new('RGB', (2 * W * 16 + 16, H * 16)); o.paste(Image.fromarray(compose(True)[..., :3]), (0, 0)); o.paste(Image.fromarray(compose(False)[..., :3]), (W * 16 + 16, 0)); o.save(a.png)
