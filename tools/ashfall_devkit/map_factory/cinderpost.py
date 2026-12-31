#!/usr/bin/env python3
"""Cinderpost, in the Obsidian Expanse: a mining camp on a shelf of black rock inside a burnt-out mountain, over a lake of fire. The shaft Kaelen runs for Vaelen goes into the cliff at its back.

Our own place, from pieces of the Lost Age: the cliffs and the mine's mouth of map 204, the lava and loose rocks of map 213, the huts of map 102. `cinderpost.py --png OUT.png`"""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import deepberth as D
import last_quays as L

W, H = 44, 40
art, recolour, over = D.art, D.recolour, D.over
MOUTH = (21, 9)                                                       # the shaft: its square, in the foot of the cliff
HUT = (4, 12, 9, 17)                                                 # on map 102; its door is the middle square of the row above the last
HUTS = ((5, 16), (31, 13), (35, 19), (4, 27), (12, 13))                         # left, top; the first is the cookhouse
WAYS = (((21.5, 40), (20.4, 35), (22.6, 30), (22.4, 26), (19.6, 21), (20.4, 16.5), (22, 13), (21.9, 9)), ((20.4, 22), (15, 22.4), (10, 21.6), (7.4, 21.4)), ((19.8, 19), (25, 20.4), (29, 19.6), (33.5, 18.4)), ((29, 19.8), (32.6, 24.2), (37.4, 24.8)), ((21.6, 31), (16, 33.4), (10, 32.4), (6.6, 32.6)), ((14.4, 18.4), (15, 20), (17, 21.6)))
LAKE = ((37, 37, 9.5, 7.6), (43, 31, 4.5, 6), (30.4, 39, 4.6, 4.2), (1, 38.5, 5.2, 3))
RIVERS = (((2.5, 11.4), (2.5, 38)), ((41.5, 11.2), (41.5, 28)))      # fire out of the cliff, down either side of the camp
SPOUTS = (1.5, 40.5)                                                      # where it comes out, two squares wide
RAILS = (('v', 22, 9, 23), ('NE', 22, 24), ('h', 25, 24, 29))
FIRES = ((19, 12), (26, 18), (18, 24), (25, 33), (11, 26), (35, 26))
BOULDERS = ((30, 26), (28, 27), (31, 24), (9, 14), (27, 12), (17, 36), (36, 13))
CLIFF = 9.4                                                           # the foot of the cliff at the back
THINGS = (('crates', 14, 11), ('barrel', 17, 11), ('crates', 25, 11), ('barrel', 12, 22), ('barrel', 13, 21), ('wood', 5, 23), ('wood', 11, 20), ('crate', 30, 20), ('barrel', 10, 19), ('barrel', 4, 33), ('wood', 30, 17), ('crates', 24, 36), ('barrel', 39, 26), ('crates', 11, 28), ('crate', 24, 27), ('wood', 14, 33))
ROCKS = (('stack', 28, 30), ('one', 17, 14), ('one', 28, 14), ('two', 16, 27), ('one', 24, 35), ('two', 15, 37), ('stack', 9, 36), ('one', 29, 24), ('two', 38, 17), ('one', 5, 22), ('stack', 18, 20), ('two', 12, 15), ('one', 31, 29))
ROCK = {'one': (21, 14), 'two': (20, 13), 'stack': (19, 13)}         # one square each on map 213


def basalt(h, l, s): return (.72, min(.7, l * .66 + .02), .18)
def glass(h, l, s): v = (l - .22) / .5; return (.74 - .03 * v, float(np.clip(.07 + .16 * max(v, 0) + .46 * max(v, 0) ** 3, .05, .72)), .26)
def ash(h, l, s): return (.70, min(.7, l * 1.25 + .09), .13)
def hide(h, l, s): return (.05, min(.62, l * .62), .30) if s > .25 else (.70, l * .6, .12)
def slate(h, l, s): return (.72, min(.6, l * .56), .16)


def cliff(width, height):
    """map 209's rock in facets, turned to black glass. Laid from the foot up, every other course moved over so that it doesn't line up"""
    a = art(209, (22, 25, 26, 27)); a = np.concatenate([a, np.roll(a, 32, 1)], 0); a = np.tile(a, (height // a.shape[0] + 1, width // a.shape[1] + 1, 1))[:height, :width]; return recolour(a, glass)


def far(X, Z, ways):
    d = np.full(X.shape, 99.)
    for w in ways:
        for (a, b), (c, e) in zip(w, w[1:]): vx, vz = c - a, e - b; t = np.clip(((X - a) * vx + (Z - b) * vz) / (vx * vx + vz * vz), 0, 1); d = np.minimum(d, np.hypot(X - a - t * vx, Z - b - t * vz))
    return d


def hut(seed):
    """one of map 102's, off its sand: canvas and hides for the straw, black stone for the foot"""
    from scipy.ndimage import binary_fill_holes, label
    c = art(102, HUT, (0, 1)); r, g, b = (c[..., i].astype(int) for i in range(3)); Z, X = np.mgrid[:80, :80]; straw = (r > g) & (g > b + 45) & (Z < 62); foot = (Z >= 44) & (Z < 79) & (np.abs(X - 40) < 25 - np.maximum(0, Z - 66) * .4) & ~((r > 195) & (g > 150) & (b > 90)) & ~((np.abs(r - 192) < 22) & (np.abs(g - 128) < 22) & (np.abs(b - 92) < 24))
    on = binary_fill_holes(straw | foot); ids, n = label(on); on = ids == np.bincount(ids[ids > 0]).argmax(); a = c.copy(); a[~on] = 0
    a[(np.abs(X - 40) > 29) & (Z > 34) & ~straw] = 0; a[(np.abs(X - 40) > 31) & (Z > 34)] = 0
    c2 = np.zeros_like(a); body = (np.abs(X - 40) < 25) & (Z > 52) & (Z < 78 - np.maximum(0, np.abs(X - 40) - 17) * .8); c2[body] = (92, 84, 80, 255); a = np.where((a[..., 3:] > 0), a, c2)      # stone where the sand had been taken away
    top = recolour(a, lambda h, l, s: (.07, min(.72, l * .86), .24)); low = recolour(a, lambda h, l, s: (.72, min(.6, l * .62), .15)); q = straw & (Z < 60); return np.where((q | (Z < 44))[..., None], top, low)


def compose():
    n = np.random.default_rng(31); Z, X = np.mgrid[:H * 16, :W * 16] / 16 + 1 / 32; noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(X.shape), q)); quick, fine, slow = noise(8), noise(1.8), noise(26); fine = np.tile(fine[:32, :32], (H // 2, W // 2))      # small roughness repeats, so that its tiles do
    t = lambda a: np.tile(a, (H * 16 // a.shape[0] + 1, W * 16 // a.shape[1] + 1, 1))[:H * 16, :W * 16]
    low = t(recolour(art(143, (12, 14, 16, 16)), ash)); trod = t(recolour(art(143, (12, 14, 16, 16)), lambda h, l, s: (.06, min(.7, l * 1.55 + .10), .16)))
    m = far(X, Z, WAYS) + quick * .30 + fine * .05 < 1.05; low[m] = trod[m]; edge = m & (distance_transform_edt(m) < 2.5); low[edge, :3] = (low[edge, :3] * .82).astype(np.uint8) & 248
    # the lake: fire, a crust of dark along its shore, and its light on the ground beside it
    d = np.min([np.hypot((X - a) / c, (Z - b) / e) for a, b, c, e in LAKE], 0) + quick * .045 + slow * .05; lava = (d < 1) | (far(X, Z, RIVERS) + .07 * np.sin(Z * np.pi) + .05 * np.sin(Z * np.pi * 2 + X) < .85); fire = t(art(213, (12, 5, 14, 7))); shore = distance_transform_edt(~lava); inside = distance_transform_edt(lava)
    for k, f in ((15, (1.28, .94, .72)), (8, (1.56, .98, .66))): q = ~lava & (shore + fine * 2 < k); low[q, :3] = np.clip(low[q, :3] * np.array(f) ** (.5 if k > 17 else .62), 0, 248).astype(np.uint8) & 248
    low[~lava & (shore < 5), :3] = (40, 24, 32); low[~lava & (shore < 2.2), :3] = (88, 40, 32); low[lava] = fire[lava]; low[lava & (inside < 2.2), :3] = (120, 24, 16); low[lava & (inside >= 2.2) & (inside < 4.2), :3] = (248, 216, 96)
    skin = gaussian_filter(np.random.default_rng(12).standard_normal((64, 96)), (4, 7), mode='wrap'); skin = np.tile(skin / skin.std(), (H // 4 + 1, W // 6 + 1))[:H * 16, :W * 16]; crust = (X > 24) & lava & (inside > 12) & (skin > 1.5); low[crust, :3] = (104, 32, 24); low[crust & (distance_transform_edt(crust) > 2.2), :3] = (56, 24, 32)
    # the cliff at the back, and what stands on either side of the camp
    foot = CLIFF + np.interp(X[0], (0, 6, 12, 18, 24, 30, 36, 44), (3.4, 1.8, .8, .0, .0, .7, 1.8, 3.2)); foot = np.round((foot + gaussian_filter(n.standard_normal(W * 16), 22) * 3.2) * 16).astype(int); wall = cliff(W * 16, H * 16); high = np.zeros_like(low); up = np.zeros(X.shape, bool)
    for x in range(W * 16):
        up[:foot[x], x] = True; top = foot[x] - 66
        step = (foot[x] + 4) // 8 * 8; rows = np.arange(max(0, top), foot[x]); low[rows, x] = wall[(rows - step) % 64, x]; low[:max(0, top), x] = wall[:max(0, top), x]
    import mine_things as T
    for x in SPOUTS: T.spout(low, x, int(foot[int(x * 16) + 16]) + 3, glass)
    for x, w_ in ((14, 5), (24, 5), (31, 4)): T.shoring(low, x, int(min(foot[x * 16 + 8], foot[(x + w_) * 16 - 8])) + 1, w_)
    side = np.minimum(X + .9 * np.sin(Z * .8) * .5 + quick * .10, W - X + .9 * np.sin(Z * .7 + 2) * .5 + quick * .10); flank = (side < 1.2) & ~lava & ~up; up |= flank; low[flank] = wall[flank]
    base = up & ~np.roll(up, -1, 0); below = np.zeros(X.shape); 
    for y in range(1, H * 16): below[y] = np.where(up[y], 0, np.where(up[y - 1], 1, np.where(below[y - 1] > 0, below[y - 1] + 1, 0)))
    s = (below > 0) & (below < 9) & ~lava; low[s, :3] = (low[s, :3] * .55).astype(np.uint8) & 248; rim = up & (distance_transform_edt(up) < 2.4) & ~(np.arange(H * 16)[:, None] < 3); low[rim, :3] = (24, 16, 32)
    Y = np.arange(H * 16)[:, None]; tier = foot[None] - Y; ledge = up & ~flank & (tier > 64) & (tier < 68); low[ledge, :3] = (136, 120, 152); hi = up & ~flank & (tier >= 68); low[hi, :3] = (low[hi, :3] * .55).astype(np.uint8) & 248; low[up & ~flank & (tier >= 58) & (tier <= 64), :3] = (96, 84, 112)
    ev = np.where((up | lava | (shore < 5)).reshape(H, 16, W, 16).mean((1, 3)) > .38, 255, 0)
    mx, mz = MOUTH; a = art(204, (6, 8, 7, 10)); r = a[..., :3].astype(int).sum(-1); hole = np.zeros((44, 32, 4), np.uint8); hole[...] = (8, 0, 16, 255); Hz, Hx = np.mgrid[:44, :32]; arch = ((Hx - 15.5) / 14.5) ** 2 + (np.minimum(Hz, 16) / 16. - 1) ** 2 < 1; hole[~arch] = 0
    beam = np.zeros((52, 48, 4), np.uint8); wood = lambda q, l: q.__setitem__((..., slice(0, 4)), (*l, 255))
    for x0, x1 in ((2, 9), (39, 46)): wood(beam[6:52, x0:x1], (88, 56, 48)); wood(beam[6:52, x0:x0 + 2], (136, 96, 72)); wood(beam[6:52, x1 - 1:x1], (40, 24, 32))
    wood(beam[2:9, 0:48], (104, 68, 56)); wood(beam[2:4, 0:48], (152, 108, 80)); wood(beam[8:9, 0:48], (40, 24, 32)); z = foot[mx * 16 + 16]; over(low, hole, mx * 16, z - 44); over(low, beam, mx * 16 - 8, z - 52)
    mzr = z // 16; ev[mzr - 3:mzr, mx - 1:mx + 3] = 255; ev[mzr - 1:mzr + 1, mx:mx + 2] = 0; ev[mzr - 1, mx:mx + 2] = 3
    todo = []; doors = []
    for i, (x, z) in enumerate(HUTS):
        a = hut(i); a = a[:, ::-1] if i % 2 else a; todo.append((z + 4.8, x, z, a)); f = (a[..., 3] > 0).reshape(5, 16, 5, 16).mean((1, 3)); q = ev[z:z + 5, x:x + 5]; q[f > .16] = 255; doors.append((x + 2, z + 4))
    ev[doors[4][1], doors[4][0]] = 41; ev[doors[0][1], doors[0][0]] = 42                 # somebody asleep; the cookhouse
    stuff = {'barrel': L.item(L.BARREL), 'crate': L.item(D.CRATE), 'crates': L.item(D.CRATES), 'wood': L.item(L.WOODPILE)}
    T.rails(low, *RAILS); stuff['crates'] = None
    for x, z in FIRES:
        assert ev[z, x] == 0, ('fire', x, z); todo.append((z + 1, x - .5, z + 1 - 44 / 16, T.bowl())); ev[z, x] = 255
    for i, (x, z) in enumerate(BOULDERS):
        a = T.boulder(); a = a[:, ::-1] if i % 2 else a
        if (ev[z, x:x + 2] == 0).all(): todo.append((z + 1, x, z + 1 - a.shape[0] / 16, a)); ev[z, x:x + 2] = 255
        else: print('no room for a boulder', x, z)
    for k, x, z in THINGS:
        a = T.pile() if k == 'crates' else recolour(stuff[k], lambda h, l, s: (h, l * .74, s * .8)); w = (a.shape[1] + 15) // 16
        if (ev[z, x:x + w] == 0).all(): todo.append((z + 1, x, z + 1 - a.shape[0] / 16, a)); ev[z, x:x + w] = 255
        else: print('no room for', k, x, z)
    for k, x, z in ROCKS:
        a = art(213, (*ROCK[k], ROCK[k][0] + 1, ROCK[k][1] + 1), (0, 1)); r, g, b = (a[..., i].astype(int) for i in range(3)); a = a.copy(); a[~(r > b + 24)] = 0; a = recolour(a, basalt)
        if ev[z, x] == 0: todo.append((z + 1, x, z, a)); ev[z, x] = 255
    for _, x, z, a in todo:
        s = np.zeros_like(low); q = a.copy(); q[:a.shape[0] // 2] = 0; over(s, q, int(x * 16) + 4, int(z * 16) + 3); m = (s[..., 3] > 0) & ~up; low[m, :3] = (low[m, :3] * .66).astype(np.uint8) & 248
    for _, x, z, a in sorted(todo, key=lambda q: q[0]): over(high, a, int(x * 16), int(z * 16))
    ev[H - 1, ev[H - 1] == 0] = 1; seen, st = {(21, 38)}, [(21, 38)]
    while st:
        x, z = st.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255: seen.add(q); st += [q] if ev[q[1], q[0]] == 0 else []
    lost = [(int(x), int(z)) for z, x in np.argwhere(ev != 255) if (x, z) not in seen]; print('doors', doors, 'mouth', (mx, mzr), 'cut off', len(lost), 'open', len(seen))
    for x, z in lost: ev[z, x] = 255
    return low, high, ev, lava


def light(im, lava):
    """no moon in here: what light there is comes off the lake"""
    k = np.clip(gaussian_filter(lava.astype(float), 62) * 2.6, 0, 1); k = np.full_like(k, .5)      # the same everywhere: rings of light would cost more tiles than everything that stands here
    f = np.array([.88, .84, 1.02]) + np.array([.30, .10, -.16]) * k[..., None]; f[lava] = 1; out = im.copy(); out[..., :3] = np.clip(im[..., :3] * f, 0, 248).astype(np.uint8) & 248; return out


if __name__ == '__main__':
    from tla_pieces import Canvas, pack
    D.W, D.H = W, H; L.W, L.H = W, H
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); a = p.parse_args(); low, high, ev, lava = compose(); low, high = light(low, lava), light(high, lava); high[high[..., 3] == 0] = 0
    if a.draft: im = low.copy(); over(im, high, 0, 0); im = im[..., :3]; Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1); raise SystemExit
    D.sink(low, high, ev); low, high = D.balance(low, high, 1498, keep={low[y:y + 8, x:x + 8].tobytes() for y in range(23 * 16, 26 * 16, 8) for x in range(22 * 16, 31 * 16, 8)}); c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, high, 13)
    if a.png: im = D.picture(c, np.zeros((H * 16, W * 16, 3), np.uint8)); Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.overlay(im, ev, a.png.replace('.png', '_walk.png'), 1)
    if a.write: print(pack(c, 'fab_cinderpost', 'Field_FabCinderpost', 'Our own place, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/cinderpost.py', (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), split=True))
