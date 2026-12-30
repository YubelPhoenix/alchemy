#!/usr/bin/env python3
"""The Cascade Grotto (Drowned Reach): ledges in a cave, and the falls that come down across them. The plan is ours (grotto_plan.py). The rock is the Lost Age's
blue caves (maps 135 to 140), chosen square by square as in salt_vein.py; the falling water is map 202's, the lake map 144's."""
import argparse, ctypes, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
import deepberth as D
import grotto_plan as P
from deepberth import art
from grotto_plan import W, H, VOID, WALL, FLOOR, PIT, WATER

PICK = 'grotto'


def use(plan, pick):
    """draw another plan with the same rock and water (rope_bridge.py)"""
    global P, W, H, PICK
    P, W, H, PICK = plan, plan.W, plan.H, pick; D.W, D.H = W, H; D.GLOW = np.zeros((H * 16, W * 16), bool)


use(P, PICK)
MAPS = (135, 136, 137, 138, 139, 140)


def is_floor(a): r, g, b = (a[..., i].astype(int) for i in range(3)); return (r > 150) & (b > 180) & (r > g + 28)
def is_water(a): r, g, b = (a[..., i].astype(int) for i in range(3)); return (b > 225) & (g > 145) & (r < 150)
def is_pit(a): r, g, b = (a[..., i].astype(int) for i in range(3)); return (r == 0) & (g < 42) & (b < 112) & (b > 0)


def sources():
    if not sources.kept:
        for n in MAPS:
            whole = art(n, (0, 0, 64, 64), (0, 1, 2))[..., :3]
            for flip in (0, 1):
                im = whole[:, ::-1] if flip else whole; q = im.reshape(64, 16, 64, 16, 3).transpose(0, 2, 1, 3, 4)
                f, w, p = (k(q).mean((2, 3)) for k in (is_floor, is_water, is_pit)); lit = (q.sum(-1) > 0).mean((2, 3))
                r, g, b = (q[..., i].astype(int) for i in range(3)); odd = (((g > b + 12)) | (r > b + 40)).mean((2, 3))
                lab = np.where(f > .5, FLOOR, np.where(p > .5, PIT, np.where(lit > .45, WALL, VOID)))
                sources.kept.append((q, lab, f, lit, np.maximum(odd, w)))
    return sources.kept


sources.kept = []


def lay(goal, seed=1, sweeps=220):
    S = sources(); spots, hood, tiles, feats = [], [], [], []; near = [(z, x) for z in range(-3, 4) for x in range(-3, 4)]
    wt = np.array([{0: 260, 1: 60, 2: 9, 3: 2}[max(abs(z), abs(x))] for z, x in near], np.float32)
    for si, (im, lab, f, lit, bad) in enumerate(S):
        L = np.pad(lab, 3); hole = ((im.sum(-1) == 0).mean((2, 3)) > .05) & np.array([[not (np.pad(lab, 1)[z:z + 3, x:x + 3] == VOID).any() for x in range(64)] for z in range(64)])        # their ways in and out are not ours
        for z in range(1, 63):
            for x in range(1, 63):
                if bad[max(0, z - 1):z + 2, x - 1:x + 2].max() > .01 or hole[z, x]: continue
                if lab[z, x] == FLOOR and f[z, x] < .97 and (np.pad(lab, 1)[z:z + 3, x:x + 3] == FLOOR).all(): continue        # a loose stone
                spots.append((si, z, x)); hood.append(L[z:z + 7, x:x + 7].ravel()); tiles.append(im[z, x]); feats.append((f[z, x], lit[z, x]))
    T = np.array(tiles, np.float32); hood = np.array(hood); F = np.array(feats); key, keep = {}, []
    for i, (t, h) in enumerate(zip(T, hood)):
        k = (t.tobytes(), h.reshape(7, 7)[1:6, 1:6].tobytes())
        if k not in key: key[k] = i; keep.append(i)
    spots = [spots[i] for i in keep]; hood, T, F = hood[keep], T[keep], F[keep]; K = len(spots); print('squares to choose from', K, flush=True)
    G = np.pad(goal, 3); G[-3:] = G[-4]; want = np.array([[G[z:z + 7, x:x + 7].ravel() for x in range(W)] for z in range(H)]).reshape(H * W, 49); cost = np.zeros((H * W, K), np.float32)
    for j in range(49): cost += wt[j] * (want[:, j, None] != hood[None, :, j])
    r9 = want.reshape(-1, 7, 7)[:, 2:5, 2:5].reshape(-1, 9); cost += 900 * ((r9 == FLOOR).all(1)[:, None] & (F[None, :, 0] < .995)); cost += 900 * ((r9 == VOID).all(1)[:, None] & (F[None, :, 1] > 0))
    look = [np.pad(s[0], ((1, 1), (1, 1), (0, 0), (0, 0), (0, 0))) for s in S]
    def beside(dz, dx):
        a = np.array([look[si][z + 1 + dz, x + 1 + dx] for si, z, x in spots], np.float32).reshape(K, -1); b = T.reshape(K, -1); c = np.array([look[si][z + 1 - dz, x + 1 - dx] for si, z, x in spots], np.float32).reshape(K, -1)
        d1 = ((a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None] - 2 * a @ b.T) / a.shape[1]; d2 = ((b ** 2).sum(1)[:, None] + (c ** 2).sum(1)[None] - 2 * b @ c.T) / a.shape[1]
        return (200 * np.minimum(1, np.sqrt(np.maximum(np.minimum(d1, d2), 0)) / 42)).astype(np.float32)
    fr, fd = beside(0, 1), beside(1, 0); so = Path('/tmp/salt_vein.so'); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', str(so), str(Path(__file__).with_name('salt_vein.c')), '-lm'], check=True)
    f = ctypes.CDLL(str(so)).solve; f.restype = ctypes.c_double; ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    cost, fr, fd = (np.ascontiguousarray(a) for a in (cost, fr, fd)); pick = np.zeros(H * W, np.int32)
    print('fit', round(f(H, W, K, ptr(cost), ptr(fr), ptr(fd), ptr(pick), sweeps, ctypes.c_double(60), ctypes.c_ulonglong(seed))), flush=True)
    return np.array(spots)[pick.reshape(H, W)]


def rock(t):
    """the bare cave, no water in it: a picture"""
    goal = np.where(t == WATER, FLOOR, t); keep = Path(f'/tmp/{PICK}_pick.npz'); old = np.load(keep) if keep.exists() else None
    if old is not None and old['goal'].shape == goal.shape and (old['goal'] == goal).all(): at = old['at']
    else: at = lay(goal); np.savez(keep, goal=goal, at=at)
    S = sources(); im = np.zeros((H * 16, W * 16, 4), np.uint8); im[..., 3] = 255
    for z, x in np.ndindex(H, W): si, a, b = at[z, x]; im[z * 16:z * 16 + 16, x * 16:x * 16 + 16, :3] = S[si][0][a, b]
    return im


STEPS, SPARE = 8, (0, 0)                             # the pieces a fall is made of stand in the free quarter of the grid, from this square of it
SHADES = np.array([(88, 72, 168), (128, 112, 208), (176, 168, 240), (232, 232, 248)], np.uint8)
STILL = np.array([(40, 24, 96), (48, 40, 120), (64, 56, 144), (96, 88, 184)], np.uint8)


def dusk(im):
    """the cave in this world's light: its lilac floor a dim violet grey, its rock as it was but for the brightest"""
    a = im[..., :3].astype(float); f = is_floor(im); lum = a @ (.3, .59, .11); out = a * (.86, .84, .92)
    out[f] = (np.stack([lum * .60 + 4, lum * .54 + 2, lum * .76 + 14], -1))[f]; im = im.copy(); im[..., :3] = np.clip(np.round(out / 8) * 8, 0, 248); return im


def levels(a, q): a = a[..., :3].astype(float) @ (.3, .59, .11); return np.digitize(a, np.percentile(a, q))
def strip(step=0):
    """three squares by two of falling water: 0 lets the rock behind it show"""
    a = levels(art(202, (2, 20, 5, 22)), (12, 50, 82, 95)); r = np.random.RandomState(6)
    for x, p in ((0, .8), (1, .5), (2, .2)):                               # ragged at the sides
        for q in (x, 47 - x): a[np.repeat(r.rand(8) < p, 4), q] = 0
    return np.roll(a, step * 4, 0).astype(np.uint8)


def still(step=0):
    """Standing water, two squares by two: the Lost Age's river (map 202), its ripples rocking a little. One square repeated read as rows of dashes."""
    a = np.roll(levels(art(202, (26, 22, 28, 24)), (30, 74, 95)), (13, 10), (0, 1)); return np.roll(a, ((step + 1) // 2 % 4 if step < 5 else (8 - step + 1) // 2), 1).astype(np.uint8)


def white(a, least=150):
    """the foam of a piece, in this water's colours, and nothing else of it"""
    g, r = a[..., 1].astype(int), a[..., 0].astype(int); keep = (g > least) & (a[..., 3] > 0); lv = np.digitize(r, (60, 150, 215)); out = np.dstack([SHADES[lv], np.where(keep, 255, 0).astype(np.uint8)]); out[~keep] = 0; return out


def foam(): return white(art(202, (7, 15, 10, 17)))[3:19]                      # where a fall meets what is under it
def lip(): return white(art(202, (2, 19, 5, 20)))                              # and where water goes over an edge


def stones():
    """the caves' loose stones, lifted off their floor"""
    out = []
    for x, z in ((6, 8), (15, 8), (16, 9)): a = art(140, (x, z, x + 1, z + 1), (0, 1, 2)); b = dusk(a); b[is_floor(a) & (np.abs(np.gradient(a[..., :3].astype(float).sum(-1))[0]) < 200)] = 0; out.append(D.lone(b))
    return out


def sprigs():
    """crystal of the Lost Age's crystal chamber (map 87), in Nereth's violet"""
    from stair_road import pieces, bare
    return [D.recolour(bare(a), lambda h, l, s: (.76, min(.9, l * .95 + .05), .55)) for a in pieces()['sprigs']]


def mouth():
    """a way into the rock: the Lost Age's own opening, two squares high"""
    return art(140, (18, 19, 19, 21), (0, 1, 2))


def noise(seed=3):
    from scipy.ndimage import gaussian_filter
    n = gaussian_filter(np.random.RandomState(seed).randn(H * 16, W * 16), 5); return n / n.std()


def water(im, t, bare):
    """The lake and the basin: moving squares where it is all water, painted ones along its edge. Returns the picture and the squares that move (of 8 pixels)."""
    from scipy.ndimage import distance_transform_edt, binary_erosion, binary_dilation, binary_opening
    by = binary_dilation(t == WATER, np.ones((3, 3))) & (t == WALL) & ~binary_dilation(t == FLOOR, np.ones((3, 3)))
    w = np.kron(t == WATER, np.ones((16, 16), bool)) | np.kron(by, np.ones((16, 16), bool)) & binary_opening(bare, np.ones((6, 6))); shore = np.kron(t == FLOOR, np.ones((16, 16), bool)); rough = noise()
    d = np.where(w, distance_transform_edt(~shore), -distance_transform_edt(~w)); wet = (w | shore) & (d + rough * 3.2 > .5) & (d > -14); wet &= ~(w & ~bare & (distance_transform_edt(~shore) > 18))
    flat = STILL[np.tile(still(), (H // 2 + 1, W // 2 + 1))[:H * 16, :W * 16]]
    out = im.copy(); out[wet, :3] = flat[wet]
    for k in range(1, 7): out[wet & np.roll(~wet & ~shore, k, 0), :3] = STILL[0] * .75 if k > 3 else (72, 64, 152) if k < 2 else STILL[0]        # under the rock
    edge = wet & ~binary_erosion(wet, np.ones((3, 3)), border_value=1); dry = ~wet & (shore | w)
    near = distance_transform_edt(~(shore & ~wet)) < 3; out[edge & near, :3] = (120, 112, 200)
    south = np.zeros_like(wet)
    for k in range(1, 7):                                                  # the bank's side, where it faces us; its lit edge, where it does not
        r = dry & np.roll(wet, -k, 0) & ~south & shore; out[r, :3] = ((24, 32, 80), (32, 56, 104), (40, 72, 120), (56, 88, 136), (80, 104, 152), (136, 128, 184))[k - 1]; south |= r
    out[dry & ~south & (np.roll(wet, 1, 0) | np.roll(wet, 1, 1) | np.roll(wet, -1, 1)) & shore, :3] = (152, 144, 200)
    q = wet.reshape(H * 2, 8, W * 2, 8).all((1, 3)) & (out[..., :3] == flat).all(-1).reshape(H * 2, 8, W * 2, 8).all((1, 3)) & ~edge.reshape(H * 2, 8, W * 2, 8).any((1, 3)); return out, q


def depth(im, t):
    """the drop: its rock goes into the dark, raggedly"""
    from scipy.ndimage import distance_transform_edt
    p = np.kron(t == PIT, np.ones((16, 16), bool)); z0 = min(z for z, _ in np.argwhere(t == PIT)) * 16; Z, X = np.mgrid[:H * 16, :W * 16]; n = noise(5)
    void = distance_transform_edt(~np.kron(t == VOID, np.ones((16, 16), bool))); out = im.copy(); f = np.clip(1.15 - (Z - z0 - 16) / 84 + n * .06, 0, 1) * np.clip(void / 14 + n * .12, 0, 1)
    f = np.floor(f * 5) / 4; v = np.clip(im[..., :3] * (np.minimum(f, 1)[..., None]), 0, 248); out[p, :3] = (np.round(v / 8) * 8)[p]; low = max(z for z, _ in np.argwhere(t == PIT)) + 1; a = [x for _, x in np.argwhere(t == PIT)]; out[low * 16:low * 16 + 32, min(a) * 16:max(a) * 16 + 32, :3] = 0; return out


def rim(im, t):
    """where the floor ends over the drop: worn away unevenly, light along the edge and dark under it, never a ruled line"""
    from scipy.ndimage import gaussian_filter1d
    f = (im[..., 0] > 80) & (im[..., 0] > im[..., 1]) & (im[..., 2] > 130); pit = np.kron(np.isin(t, (PIT, WALL)), np.ones((16, 16), bool)); w = gaussian_filter1d(np.random.default_rng(4).standard_normal(im.shape[1]), 2.4); w = np.round(w / np.abs(w).max() * 5).astype(int)
    for x in range(im.shape[1]):
        for z in range(24, im.shape[0] - 24):
            if not (f[z - 6:z, x].all() and not f[z:z + 8, x].any() and pit[z:z + 8, x].all() and (t[z // 16:z // 16 + 6, x // 16] == PIT).any()): continue
            d = w[x]; up = im[z - 1, x, :3].astype(int)
            if d > 0: im[z:z + d, x, :3] = im[z - 1 - d:z - 1, x, :3]
            elif d < 0: im[z + d:z, x, :3] = im[z:z - d, x, :3]
            e = z + d; im[e - 1, x, :3] = (168, 152, 208); im[e - 2, x, :3] = (136, 120, 184); im[e, x, :3] = (72, 72, 144); im[e + 1:e + 3, x, :3] = (24, 32, 96)
    return im


def compose():
    m, t = P.kinds(); raw = rock(t); im, move = water(depth(dusk(raw), t), t, is_floor(raw)); put = lambda a, x, z: D.over(im, a, x, z)
    im = rim(im, t); hole = dusk(mouth())
    for x, z in P.MOUTHS.values(): put(hole, x * 16, (z - 1) * 16)
    for n, (x, z) in enumerate(P.STONES): assert m[z, x], (x, z); put(stones()[n % 3], x * 16, z * 16)
    for n, (x, z) in enumerate(P.CRYSTALS): assert m[z, x], (x, z); put(sprigs()[n * 7 % 5], x * 16, z * 16)
    return im, move, m, t


def overlay(state='shut'):
    """the falls, over the rock: a picture"""
    a = np.zeros((H * 16, W * 16, 4), np.uint8); q = strip(); col = np.vstack([np.zeros((1, 3), np.uint8), SHADES]); f, l = foam(), lip(); t = P.kinds()[1]
    for x0, top, foot in [(v[0], v[1], v[4]) for v in P.FALLS.values()] + P.SCENERY:
        for z in range(top, foot + 1): v = q[z % 2 * 16:z % 2 * 16 + 16]; a[z * 16:z * 16 + 16, x0 * 16:x0 * 16 + 48] = np.dstack([col[v], np.where(v > 0, 255, 0)])
        s = a[foot * 16:foot * 16 + 16, x0 * 16:x0 * 16 + 48]
        if t[foot, x0] == PIT:
            r = np.random.RandomState(4); Z = np.arange(64)[:, None]; b = a[foot * 16 - 48:foot * 16 + 16, x0 * 16:x0 * 16 + 48]; b[np.repeat(r.rand(64, 48), 1, 0) < np.clip(Z / 64, 0, 1) ** 1.3] = 0
        else:
            for x in range(48): s[np.argmax(f[:, x, 3] > 0):, x] = 0
            s[f[..., 3] > 0] = f[f[..., 3] > 0]
        if t[top, x0] == WATER: s = a[top * 16:top * 16 + 16, x0 * 16:x0 * 16 + 48]; s[l[..., 3] > 0] = l[l[..., 3] > 0]
    return a


class Flow:
    n = 'flow'; colours = [[[0, 0, 0]] + [[int(v) for v in c] for c in q] + [[0, 0, 0]] * 11 for q in (SHADES, STILL)]


def cut(q, row):
    """a picture of 0 to 4 as tiles"""
    return [(np.ascontiguousarray(q[z:z + 8, x:x + 8]).tobytes(), ('flow', row)) for z in range(0, q.shape[0], 8) for x in range(0, q.shape[1], 8)]


def falling():
    """the falls' tiles, each once, as the eight pictures it goes through"""
    out = {}
    for q in zip(*(cut(strip(k), 0) for k in range(STEPS))): out.setdefault(tuple(t for t, _ in q), None)
    assert len({q[0] for q in out}) == len(out), 'two moving tiles begin alike'; return list(out)


def animate(folder):
    """tiles_d: eight pictures of the falls' tiles and eight of the lake's sixteen, and the script that shows them"""
    a = np.zeros((256, 8, 8), np.uint8); at = 0; rows = []
    for n, (name, to) in enumerate((('fall', 0x600 - len(falling())), ('still', 1))):
        rows.append(f'channel\t0x{n:x}')
        for k in range(STEPS):
            tiles = [(q[k], None) for q in falling()] if name == 'fall' else cut(still(k) + 1, 1)
            for i, (t, _) in enumerate(tiles): a[at + i] = np.frombuffer(t, np.uint8).reshape(8, 8)
            rows.append(f'frame\t0x{0x600 + at:x}\t{len(tiles)}\t0x{to:x}\t{4 if name == "fall" else 8}'); at += len(tiles)
        rows.append('jump\t0')
    im = Image.open(folder / 'tiles_d.png'); out = Image.fromarray(a.reshape(8, 32, 8, 8).swapaxes(1, 2).reshape(64, 256), 'P'); b = np.zeros((128, 256), np.uint8); b[:64] = np.array(out); out = Image.fromarray(b, 'P')
    out.putpalette(im.getpalette()); out.save(folder / 'tiles_d.png'); old = (folder.parent / 'fab_undertow/tileset_anims.tsv').read_text().split('\n'); head = old[:old.index(next(r for r in old if r.startswith('channel')))]
    (folder / 'tileset_anims.tsv').write_text('\n'.join(head + rows + ['end']) + '\n')


def events(m):
    """what stops you, and what a square does. A square of floor that the rock hangs over is not one to walk on."""
    f = is_floor(rock(P.kinds()[1])).reshape(H, 16, W, 16).mean((1, 3)); ev = np.where(m & (f > .4), 0, 255); f = {k: n for n, k in enumerate(P.FALLS)}
    for k, (x0, _, z0, n, foot, _, _) in P.FALLS.items(): ev[z0:z0 + n, x0:x0 + 3] = 50 + f[k]                    # Whirlwind asks for the number; they stand up like a wall
    for n, (x, z) in enumerate(P.MOUTHS.values()): ev[z, x] = 10 + n if n < 4 else 255
    for n, (x, z) in enumerate(P.COMES_OUT.values()): z += int(np.argmax(~m[z:, x])) - 1; ev[z, x - 1:x + 2] = np.where(m[z, x - 1:x + 2], 14 + n, 255)
    ev[H - 1] = np.where(m[H - 1], 1, 255)
    for x, z in P.STONES + P.CRYSTALS: ev[z, x] = 255
    for n, (x, z) in enumerate(P.CHESTS): ev[z, x] = 100 + n
    return ev


def write():
    from tla_import import ROOT, MAPS as OUT
    from tla_pieces import Canvas, pack
    im, move, m, t = compose(); ev = events(m); im[(im[..., :3] == 0).all(-1)] = 0; c = Canvas(W, H); c.event = ev
    for z, x in np.argwhere((ev >= 50) & (ev < 60)): c.shape[z][x] = (0, 16, 0, 0)
    water_ = np.argwhere(move)
    for z, x in water_: im[z * 8:z * 8 + 8, x * 8:x * 8 + 8] = 0
    c.tiles = D.tiles(im, np.zeros_like(im), rows=11); s = cut(still() + 1, 1)
    for z, x in water_:
        c.tiles[0][z, x] = s[z % 4 * 4 + x % 4]
    a = overlay(); q = np.zeros((H * 16, W * 16), np.uint8)
    for i, v in enumerate(SHADES): q[(a[..., :3] == v).all(-1) & (a[..., 3] > 0)] = i + 1
    for i, tile in enumerate(cut(q, 0)):
        if any(tile[0]): c.tiles[1][i // (W * 2), i % (W * 2)] = tile
    first, high = cut(still() + 1, 1), [(q[0], ('flow', 0)) for q in falling()]
    for v in (first, high): assert len({min(np.frombuffer(t_, np.uint8).reshape(8, 8)[::a_, ::b_].tobytes() for a_ in (1, -1) for b_ in (1, -1)) for t_, _ in v}) == len(v), 'two moving tiles alike'
    print(pack(c, 'fab_cascade_grotto', 'Field_FabCascadeGrotto', 'Our own cave, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/grotto.py', (D.Mixed, Flow, D.source(91)), anims='games/tbs/src/map/fab_cascade_grotto/tileset_anims.script.lz', split=True, first=first, first_high=high))
    f = OUT / 'fab_cascade_grotto'; animate(f); g = f / 'map.txt'; rows = [r.split(' ') for r in g.read_text().split('\n')[1:] if r]; top = g.read_text().split('\n')[0]
    for z, x in np.ndindex(H, W): rows[z + H][x + W] = rows[z][x + W].split(':')[0] + ':' + rows[z][x].split(':', 1)[1]                                       # the falls again, in the free quarter: what comes back is copied from there, and what stops you with it
    g.write_text(top + '\n' + '\n'.join(' '.join(r) for r in rows) + '\n'); s = f / 'map.s'
    s.write_text(s.read_text().replace('map_header 0, 0, 128, 128, 2, 1, 3,', 'map_header 0, 0, 128, 128, 3, 2, 3,').replace('\ttreasure_spots_end', ''.join(f'\ttreasure_spot {x}, {z}, {100 + n}\n' for n, (x, z) in enumerate(P.CHESTS)) + '\ttreasure_spots_end', 1))
    out = '/* Written by tools/ashfall_devkit/map_factory/grotto.py from grotto_plan.py. */\nenum { ' + ', '.join('FALL_' + k.upper() for k in P.FALLS) + ', FALL_COUNT };\n'
    out += 'static const struct GrottoFall sGrottoFalls[] = {' + ', '.join('{%d, %d, %d, %d, %d, %d}' % (v[0], v[1], v[2], v[3], v[4], v[6]) for v in P.FALLS.values()) + '};\n'
    (ROOT / 'games/tbs/src/scene/grotto_plan.inc').write_text(out)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args(); im, move, m, t = compose()
    if args.png:
        a = overlay(); out = im.copy(); k = a[..., 3] > 0; out[k] = a[k]; Image.fromarray(out[..., :3]).save(args.png); Image.fromarray(im[..., :3]).save(args.png.replace('.png', '_dry.png'))
    if args.write: write()
