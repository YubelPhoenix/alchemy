#!/usr/bin/env python3
"""The Salt-Vein Catacombs, the old mine under Tilly's floor in Mirehaven: the camp at the foot of the ladder, the galleries between the salt pillars,
the children's room, the brine hall and the far end that fell in.

The plan is ours. Every square of it is drawn with a square of the Lost Age's caves (maps 162 and 163, and their mirror images) that has the same rock and floor
round it, chosen so that neighbours here look like neighbours there; `salt_vein.c` does the choosing. Their green rock is turned to white and rose salt.
"""
import argparse, ctypes, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
from tla_import import MAPS, ROOT, TLA
from tla_rooms import Room
import bleakwatch_rooms as R
from port_veylan import tint

ART, NAME, W, H = 'fab_salt_vein', 'Field_FabSaltVein', 62, 62
VOID, WALL, FLOOR, BRINE = 0, 1, 2, 3


def colour(row, k, c):
    import colorsys
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if .36 < h < .55 and s > .22 and c[1] > c[0] + 24:              # the green pool: brine, violet
        r, g, b = colorsys.hls_to_rgb(.72, .10 + l * .56, .34); return int(r * 255), int(g * 255), int(b * 255)
    if .12 < h < .55 and s > .03:                                   # the green rock: salt, rose where it is dark, white where it is lit
        l = min(1, .16 + l * 1.12); r, g, b = colorsys.hls_to_rgb(.93 if l < .6 else .97, l, .30 * (1 - l) + .10); return int(r * 255), int(g * 255), int(b * 255)
    if .55 < h < .8 and l > .45:                                    # the lilac floor: trodden grey salt
        r, g, b = colorsys.hls_to_rgb(.62, l * .80, .10); return int(r * 255), int(g * 255), int(b * 255)
    if .55 < h < .8:
        r, g, b = colorsys.hls_to_rgb(.70, l * .8, .28); return int(r * 255), int(g * 255), int(b * 255)
    return tuple(c)


def disc(m, x, z, r, rz=None):
    Z, X = np.mgrid[:H, :W]; m[((X - x) / r) ** 2 + ((Z - z) / (rz or r)) ** 2 <= 1] = 1


def path(m, pts, r=1.6):
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = int(3 * max(abs(x1 - x0), abs(z1 - z0))) + 1
        for t in np.linspace(0, 1, n): disc(m, x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, r)


def plan():
    """Rooms and galleries, rounded; two rows of rock are left above every floor and three between a floor and the next room's wall."""
    m = np.zeros((H, W), bool)
    disc(m, 14, 52, 9.5, 5.2); disc(m, 22, 54, 5, 3.4)                                                     # the camp
    path(m, ((14, 48), (14, 41), (10, 36), (10, 30)), 1.7)                                                # up from it, west
    path(m, ((26, 54), (34, 54), (38, 49), (38, 42)), 1.7)                                                # and along, east
    path(m, ((14, 41), (22, 41), (30, 38), (38, 42)), 1.6)                                                # the middle way between them
    disc(m, 10, 27, 6.2, 4.4)                                                                             # the children's room
    path(m, ((38, 42), (46, 42), (52, 37), (52, 30)), 1.7)
    disc(m, 52, 27, 6.4, 4.6)                                                                             # the store
    path(m, ((30, 38), (30, 28)), 1.7); path(m, ((16, 27), (24, 27), (30, 28), (38, 28), (47, 27)), 1.7)  # the long gallery
    path(m, ((30, 28), (30, 20)), 2.2)
    disc(m, 30, 13, 11.5, 6.6)                                                                            # the brine hall
    path(m, ((40, 15), (52, 16), (52, 8)), 1.7); disc(m, 52, 6, 5.6, 2.7)                                 # the far end
    for x, z in ((9, 52), (19, 51)):                                         # pillars the miners left standing
        m[z - 2:z + 2, x - 1:x + 2] = 0
    m[:3] = m[-2:] = 0; m[:, :2] = m[:, -2:] = 0
    from scipy.ndimage import binary_opening, binary_closing
    m = binary_opening(binary_closing(m, np.ones((3, 3))), np.ones((3, 3)))
    for _ in range(2):                                                                                    # no square corner where a floor narrows toward us: the rock there runs aslant
        for z in range(2, H - 3):
            for x in range(2, W - 2):
                for d in (-1, 1):
                    if not m[z, x] and m[z - 1, x] and m[z, x - d] and m[z + 1, x - d] and m[z - 1, x + d] and not m[z + 1:z + 3, x].any() and not m[z, x + d]: m[z, x] = 1
    return m


def pool():
    w = np.zeros((H, W), bool); disc(w, 30, 11, 5.4, 2.6); disc(w, 27, 12, 3, 2.2); return w


def wanted(m):
    t = np.where(m, FLOOR, VOID)
    for z in range(H):
        for x in range(W):
            if not m[z, x] and m[z + 1:z + 3, x].any(): t[z, x] = WALL
    return t


def picture(p):
    R.picture(p, '/tmp/salt_source.png', 1); return np.array(Image.open('/tmp/salt_source.png').convert('RGB')).astype(np.float32)


def sources():
    """maps 162 and 163 and their mirror images, one beside the other, with what each square shows"""
    S = []
    for n in (162, 163):
        for flip in (0, 1):
            p = Room(n, 0, 0, 64, 64, None, sun=()); q = Room(n, 0, 0, 64, 64, None, sun=())
            if flip: p.flip()
            im = picture(p).reshape(64, 16, 64, 16, 3).transpose(0, 2, 1, 3, 4); r, g, b = im[..., 0], im[..., 1], im[..., 2]
            green = ((g > b + 12) & (r > b)).mean((2, 3)); lilac = ((b > r + 8) & (r > 130)).mean((2, 3)); lit = (im.sum(-1) > 150).mean((2, 3)); other = ((r > g + 45) | (g > r + 45) | ((b > r + 60) & (im.sum(-1) > 300))).mean((2, 3))
            lab = np.where(lilac + .5 * (lit - green - lilac) > .5, FLOOR, np.where(green > .45, WALL, VOID)); ev = np.asarray(p.event)
            brine = ((g > r + 45) & (b > r + 20)).mean((2, 3)); lab = np.where(brine > .5, BRINE, lab); other = np.where(brine > .02, ((r > g + 45).mean((2, 3))), other)
            S.append((p, im, lab, green, lilac, lit, other, ev))
    return S


def lay(m, seed=1, sweeps=330):
    S = sources(); goal = wanted(m); spots = []; hood = []; tiles = []; feats = []
    near = [(z, x) for z in range(-3, 4) for x in range(-3, 4)]; wt = np.array([{0: 260, 1: 60, 2: 9, 3: 2}[max(abs(z), abs(x))] for z, x in near], np.float32)
    for si, (p, im, lab, green, lilac, lit, other, ev) in enumerate(S):
        L = np.pad(lab, 3); sand = ((im[..., 0] > im[..., 2] + 18) & (im[..., 0] > im[..., 1] + 3)).mean((2, 3)); bad = (other > .02) | (sand > .02)
        for z in range(1, 62):
            for x in range(1, 63):
                if bad[z, x]: continue
                obj = lab[z, x] == FLOOR and green[z, x] > .12 and (np.pad(lab, 1)[z:z + 3, x:x + 3] == FLOOR).all()            # a boulder, or the lip of a ledge
                if obj: continue
                spots.append((si, z, x)); hood.append(L[z:z + 7, x:x + 7].ravel()); tiles.append(im[z, x]); feats.append((green[z, x], lilac[z, x], lit[z, x]))
    T = np.array(tiles, np.float32); hood = np.array(hood); F = np.array(feats); key = {}; keep = []
    for i, (t, h) in enumerate(zip(T, hood)):                                                           # one of each
        k = (t.tobytes(), h.tobytes())
        if k not in key: key[k] = i; keep.append(i)
    spots = [spots[i] for i in keep]; hood, T, F = hood[keep], T[keep], F[keep]; K = len(spots); print('squares to choose from', K)
    G = np.pad(goal, 3); want = np.array([[G[z:z + 7, x:x + 7].ravel() for x in range(W)] for z in range(H)]).reshape(H * W, 49); cost = np.zeros((H * W, K), np.float32)
    for j in range(49): cost += wt[j] * (want[:, j, None] != hood[None, :, j])
    g1 = np.pad(goal, 1); r9 = np.array([[g1[z:z + 3, x:x + 3].ravel() for x in range(W)] for z in range(H)]).reshape(H * W, 9)
    cost += 900 * ((r9 == FLOOR).all(1)[:, None] & (F[None, :, 1] < .997)); cost += 900 * ((r9 == VOID).all(1)[:, None] & (F[None, :, 2] > .0))
    # neighbours: this square beside that one looks like what stood beside this one in the source
    look = {si: s[1] for si, s in enumerate(S)}
    def beside(dz, dx):
        n = np.array([look[si][z + dz, x + dx] for si, z, x in spots], np.float32); a, b = n.reshape(K, -1), T.reshape(K, -1); c = np.array([look[si][z - dz, x - dx] for si, z, x in spots], np.float32).reshape(K, -1)
        d1 = ((a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None] - 2 * a @ b.T) / a.shape[1]; d2 = ((b ** 2).sum(1)[:, None] + (c ** 2).sum(1)[None] - 2 * b @ c.T) / a.shape[1]
        return (200 * np.minimum(1, np.sqrt(np.maximum(np.minimum(d1, d2), 0)) / 42)).astype(np.float32)
    fr, fd = beside(0, 1), beside(1, 0); so = Path('/tmp/salt_vein.so'); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', str(so), str(Path(__file__).with_suffix('.c')), '-lm'], check=True)
    f = ctypes.CDLL(str(so)).solve; f.restype = ctypes.c_double; ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); best = None
    cost, fr, fd = (np.ascontiguousarray(a) for a in (cost, fr, fd))
    for s in range(2):
        pick = np.zeros(H * W, np.int32); v = f(H, W, K, ptr(cost), ptr(fr), ptr(fd), ptr(pick), sweeps, ctypes.c_double(60), ctypes.c_ulonglong(seed + s)); print('fit', round(v)); best = min(best or (9e99, None), (v, pick), key=lambda t: t[0])
    return S, spots, best[1].reshape(H, W), goal


# What Douse melts. The square of its left end, whether an old mine prop stands in it (then the salt is all that holds the roof), and its event.
PLUGS = {'camp west': (14, 47, 0, 50), 'camp east': (38, 46, 0, 51), 'middle': (30, 33, 1, 52), 'west': (10, 33, 0, 53), 'east': (52, 35, 1, 54), 'hall': (30, 23, 0, 55), 'last': (52, 13, 0, 56)}


def spans(m):
    """each plug fills its passage from side to side"""
    out = {}
    for k, (x, z, prop, e) in PLUGS.items():
        a = b = x
        while m[z, a - 1] or m[z - 1, a - 1]: a -= 1
        while m[z, b + 1] or m[z - 1, b + 1]: b += 1
        out[k] = (a, z - 1, b + 1 - a, 2, prop, e)
    return out


def shot(n, x, z, w, h, layer=None):
    """a piece of a Lost Age map as it is drawn there: the picture, or one layer of it cut out"""
    if layer is not None:
        from weighhouse import piece
        return piece(Room(n, 0, 0, 64, 64, None, sun=()), x, z, w, h, layer)
    im = picture(Room(n, 0, 0, 64, 64, None, sun=()))[z * 16:(z + h) * 16, x * 16:(x + w) * 16].astype(np.uint8); return np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])


def mine(x, y, w, h):
    """a piece of Altin's mine, in pixels"""
    import viewer
    im = viewer.Project(ROOT).render(0x50); im = np.array((im[0] if isinstance(im, tuple) else im).convert('RGB'))[y:y + h, x:x + w]; return np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])


def hue(im, f):
    import colorsys
    o = im.copy()
    for y, x in zip(*np.nonzero(im[..., 3])):
        h, l, s_ = colorsys.rgb_to_hls(*(im[y, x, :3] / 255.)); o[y, x, :3] = [min(255, int(v * 255)) for v in colorsys.hls_to_rgb(*f(h, l, s_))]
    return o


ROSE = lambda h, l, s_: (.94, min(.97, .10 + l * 1.02), .42 * (1 - l) + .16)
WOOD = lambda h, l, s_: (.065, l * .92, .42)


def face(w, left=1):
    """the crystal rock of the Mars cave, upright and close together, `left` of it still standing: the whole of it sinks as it melts"""
    im = shot(87, 10, 7, 5, 4)[8:48, :w * 16]; r, g, b = (im[..., k].astype(int) for k in range(3)); keep = (b > g + 40) | (im[..., :3].sum(-1) < 150); keep[9:] = 1; im[~keep, 3] = 0; im = hue(im, ROSE)
    n = int(40 * left); o = np.zeros_like(im); o[40 - n:] = im[:n]; return o


def wet(w, h, seed):
    """what is left of it: a puddle of the source's own"""
    im = shot(163, 44, 10, 5, 4); r, g, b = (im[..., k].astype(int) for k in range(3)); im[~((b > r + 60) & (b > g + 40)), 3] = 0; im = hue(im, lambda h_, l, s_: (.70, l * .62, .28)); from weighhouse import alone; im = alone(im)[:h, :w]; o = np.zeros((h, w, 4), np.uint8); x, y = (w - im.shape[1]) // 2, (h - im.shape[0]) // 2; o[y:y + im.shape[0], x:x + im.shape[1]] = im; return o


def prop(o, broken=False):
    """Altin's door frame; or, fallen, the beams that crossed its roof"""
    def wood(im, keep=None):
        r, g, b = (im[..., k].astype(int) for k in range(3)); im[~((r > g + 18) & (r > b)), 3] = 0; return hue(im, WOOD)
    h, w = o.shape[:2]
    if broken:
        beam = wood(mine(32, 4, 48, 13))
        for x, y, f in ((w - 48, h - 30, 1), (0, h - 17, 0)): over_(o[y:y + 13, x:x + 48], beam[::-1, ::-1] if f else beam)
        return o
    im = mine(32, 4, 48, 42); im[13:, 12:36, 3] = 0; k = im[..., 3] > 0; im = np.where(k[..., None], wood(im.copy()), 0).astype(np.uint8); return over_(o, im[2:42])


def rubble(w, h, stones, seed):
    o, r = np.zeros((h, w, 4), np.uint8), np.random.default_rng(seed)
    for Y in (h - 40, h - 30, h - 23, h - 16):
        for X in range(-3, w - 6, 11):
            if abs(X + 7 - w / 2) > w * .5 * (1.02 - .75 * (h - 16 - Y) / 30): continue
            s = stones[int(r.integers(len(stones)))]; y, x = Y + int(r.integers(-2, 3)), X + int(r.integers(-2, 3)); a, b = max(0, y), max(0, x); t = s[a - y:a - y + h - a, b - x:b - x + w - b]
            o[a:a + t.shape[0], b:b + t.shape[1]][t[..., 3] > 0] = t[t[..., 3] > 0]
    return o


def brine(w=0, h=0):
    """the cave's own pool, turned round, without its island and three rows shorter; the water made violet"""
    n = lambda a: np.concatenate([a[(z - 46) * 16:(z - 45) * 16] for z in (47, 48, 49, 51, 54, 55, 56, 57, 58)])
    im = shot(163, 48, 46, 9, 13); water = im[3 * 16:5 * 16, 4 * 16:6 * 16].copy(); im = n(im); r, g, b = (im[..., k].astype(int) for k in range(3))
    wet_ = (g > r + 40) & (g > b + 24); isle = np.zeros(wet_.shape, bool); isle[3 * 16 - 4:4 * 16 + 12, 3 * 16 - 6:6 * 16 + 6] = 1; full = np.tile(water, (5, 5, 1))[:im.shape[0], :im.shape[1]]
    fill = isle | (wet_ & (g < 190)); im[fill] = full[fill]
    from scipy.ndimage import binary_fill_holes, binary_dilation
    r, g, b = (im[..., k].astype(int) for k in range(3)); rock = ~((b > r + 8) & (r > 130)); m_ = binary_fill_holes(fill | (binary_dilation(fill, np.ones((3, 3)), iterations=7) & rock)); im[~m_, 3] = 0
    for y, x in zip(*np.nonzero(m_)): im[y, x, :3] = colour(0, 0, tuple(int(v) for v in im[y, x, :3]))
    im[:5] = 0; im[:20, 40:][~fill[:20, 40:] & (np.arange(im.shape[1] - 40) > 40)] = 0; fill = fill & (im[..., 3] > 0)
    from scipy.ndimage import label
    k, c = label(im[..., 3] > 0, np.ones((3, 3))); one = k == 1 + np.bincount(k.ravel())[1:].argmax(); im[~one] = 0; return im[:, ::-1], (fill & one)[:, ::-1]


def scratched(kind):
    """what was cut into the salt with a nail"""
    from PIL import ImageDraw, ImageFont
    im = Image.new('RGBA', (48, 26), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ink = (104, 72, 112, 255)
    if kind == 'letters':
        for y, big in ((1, 1), (14, 0)):
            for k, pts in enumerate((((0, 8, 3, 0, 6, 8), (1, 5, 5, 5)), ((0, 0, 0, 8, 5, 6, 0, 4, 4, 2, 0, 0),), ((6, 1, 1, 2, 1, 7, 6, 8),), ((0, 0, 0, 8, 5, 6, 5, 2, 0, 0),))):
                for s in pts: q = [(2 + k * 11 + s[i] * (1 if big else .8) + (0 if big else (k * 7) % 3), y + s[i + 1] * (1 if big else .8) + (0 if big else (k * 5) % 4)) for i in range(0, len(s), 2)]; d.line(q, fill=ink)
    else:
        for r in range(2):
            for g in range(4):
                x, y = 2 + g * 11, 2 + r * 12; [d.line((x + i * 2, y, x + i * 2, y + 7), fill=ink) for i in range(4)]; d.line((x - 1, y + 6, x + 7, y + 1), fill=ink)
    return np.array(im)


SOLID, LOOKS, DOORS, FLOORS = [], {}, {1: []}, {}


def furnish(p, m):
    global M
    M = m
    from weighhouse import Bench, piece, alone, over
    from bleakwatch_rooms import colour as warm
    house, cave, b = Room(252, 0, 0, 60, 60, warm), Room(162, 0, 0, 64, 64, colour, sun=()), Bench(p)
    crate, keg, lamp, pot = (alone(piece(house, *q)) for q in ((51, 3, 3, 3), (12, 23, 1, 1), (26, 21, 1, 1), (30, 15, 1, 1)))
    wool = lambda im: np.dstack([np.clip((im[..., :3].astype(int) * .3 + im[..., :3].mean(-1, keepdims=True) * .7) * (.92, .84, .92), 0, 255).astype(np.uint8), im[..., 3]])
    bed, table, barrow, pick = (alone(piece(house, *q)) for q in ((23, 9, 4, 2), (9, 27, 4, 2), (5, 29, 3, 2), (10, 22, 2, 2)))
    ladder = rungs(36, 6, 1, 2)
    p.spare = {}; W2 = {}
    span = spans(m); stones = [alone(v) for v in boulders(p, m)]
    grow = {k: face(w) for i, (k, (_, _, w, *_)) in enumerate(span.items())}
    for i, (k, v) in enumerate(span.items()):
        if v[4]: grow[k] = prop(grow[k])
    fall = {k: over_(rubble(v[2] * 16, 40, stones, 5 + v[2]), prop(np.zeros((40, v[2] * 16, 4), np.uint8), True)) for i, (k, v) in enumerate(span.items()) if v[4]}
    half = {k: face(v[2], .5) for i, (k, v) in enumerate(span.items())}; low = {k: face(v[2], .22) for i, (k, v) in enumerate(span.items())}
    damp = {k: wet(v[2] * 16, 32, 40 + v[2]) for i, (k, v) in enumerate(span.items())}; pool_, inside = brine()
    b.palette('salt', [*(face(5),) * 3, damp['hall'], *spikes(), *shards()]); b.palette('prop', [grow['middle'], *fall.values(), ladder, ladder]); b.palette('brine', [pool_]); b.palette('wood', [crate, keg, lamp, lamp, table, barrow, pick, pot]); b.palette('bed', [wool(bed)])
    for k, (x, z, w, h, pr, e) in span.items():
        key = 'prop' if pr else 'salt'; b.put(key, grow[k], x * 16, (z + h) * 16 - 40)
        for j, i in np.ndindex(h, w): p.event[z + j, x + i] = e
    b.put('brine', pool_, 26 * 16, 105)
    for j, i in np.ndindex(10, 9):
        if np.pad(inside, ((9, 7), (0, 0)))[j * 16:j * 16 + 16, i * 16:i * 16 + 16].mean() > .3: p.event[6 + j, 26 + i] = 255
    place(b, dict(crate=crate, keg=keg, lamp=lamp, pot=pot, bed=wool(bed), table=table, barrow=barrow, pick=pick, ladder=ladder, letters=scratched('letters'), days=scratched('days'), fallen=over_(rubble(80, 44, stones, 9), prop(np.zeros((44, 80, 4), np.uint8), True))), house, p)
    # The pictures the scene swaps in: for each plug half gone, nearly gone, a wet floor, and for a propped one the fallen roof. Three rows of squares each, in the last quarter.
    from copy import copy
    order = ('half', 'low', 'damp', 'fall')
    for i, (k, (x, z, w, h, pr, e)) in enumerate(span.items()):
        for s, pics in enumerate((half, low, damp, fall)):
            if k not in pics: continue
            saved = {l: p.art[l].copy() for l in (2,)}; 
            for j, q in np.ndindex(3, w): p.art[2][z - 1 + j, x + q] = p.blank
            b.put('prop' if pr else 'salt', pics[k], x * 16, (z + h) * 16 - pics[k].shape[0])
            for j, q in np.ndindex(3, w): p.spare[s * 6 + q, i * 3 + j] = int(p.art[2][z - 1 + j, x + q])
            p.art[2] = saved[2]
    p.files = [p.files[0], *(b.S[k * 512:k * 512 + 512] for k in range(3)), p.files[4]]; p.colours = np.asarray(p.colours).astype(int) & 248
    print('palette rows', sorted(b.taken), 'tiles of ours', len(b.made), 'left', 1536 - len(b.used)); print('plugs', span)


def over_(o, im):
    o[im[..., 3] > 0] = im[im[..., 3] > 0]; return o


def boulders(p, m):
    """loose stones as they lie on the source's floor, in our colours"""
    out = []
    for q, im, lab, green, lilac, lit, other, ev in sources()[::2]:
        for z in range(2, 62):
            for x in range(2, 62):
                c = im[z, x]; r, g, b = c[..., 0], c[..., 1], c[..., 2]; a = ~((b > r + 8) & (r > 130))
                if (lab[z - 1:z + 2, x - 1:x + 2] == FLOOR).all() and .3 < a.mean() < .8 and not a[0].any() and a[:, 8].any() and other[z, x] < .02:
                    ys, xs = np.nonzero(a); v = np.zeros((16, 16, 4), np.uint8)
                    for y, X in zip(ys, xs): v[y, X] = (*colour(0, 0, tuple(int(t) for t in c[y, X])), 255)
                    out.append(v)
    print('stones', len(out)); return out[:8]


def rungs(x, z, w, h):
    """the source's ladder, or the hole with one in it, without the rock behind"""
    q = Room(162, 0, 0, 64, 64, None, sun=()); im = picture(q)[z * 16:(z + h) * 16, x * 16:(x + w) * 16].astype(int); r, g, b = im[..., 0], im[..., 1], im[..., 2]
    red = (r > g + 24) & (r > b); o = np.zeros((*red.shape, 4), np.uint8); lum = im.sum(-1) // 3
    o[red] = np.stack([np.clip(lum * 1.55 + 10, 0, 255), np.clip(lum * 1.05, 0, 255), np.clip(lum * .82, 0, 255), np.full(lum.shape, 255)], -1)[red].astype(np.uint8)
    from scipy.ndimage import binary_dilation
    rim = binary_dilation(red, np.ones((3, 3))) & ~red; o[rim] = (40, 24, 40, 255); return o


def hatch():
    """the hole in Tilly's floor: the Lost Age's own, with its ladder, in wood like the rest of the house"""
    im = shot(252, 27, 41, 3, 4)[17:49, 9:39]; o = hue(im, lambda h, l, s_: (.075, l * (.62 if s_ > .5 else .5), .42)); o[im[..., :3].sum(-1) < 60, :3] = (24, 16, 32); return o


BEDS = ((11, 49), (11, 51), (5, 52), (11, 53), (8, 55), (13, 55))
CRYSTALS = ((20, 10), (21, 14), (24, 7), (37, 8), (39, 12), (35, 17), (25, 17), (17, 28), (27, 27), (34, 29), (44, 29), (57, 26), (21, 42), (43, 43), (48, 39), (49, 17), (53, 15), (6, 29))


def lifted(n, x, z, h, keep):
    """something standing on a floor, by its own colours"""
    from weighhouse import alone
    im = shot(n, x, z, 1, h); r, g, b = (im[..., k].astype(int) for k in range(3)); im[~keep(r, g, b), 3] = 0
    from scipy.ndimage import binary_fill_holes
    k = binary_fill_holes(im[..., 3] > 0); im[..., 3] = np.where(k, 255, 0); c = alone(im); o = np.zeros((c.shape[0], 16, 4), np.uint8); a = (16 - c.shape[1]) // 2; o[:, a:a + c.shape[1]] = c; return o


def spikes():
    grey = lambda r, g, b: ~(r > b + 34) & ~(b > r + 10) & (r < 215)
    return [hue(lifted(58, x, z, h, grey), lambda h_, l, s_: (.95, min(.96, l * 1.28 + .06), .16)) for x, z, h in ((12, 23, 1), (14, 22, 2), (17, 22, 2), (12, 23, 1))]


def shards():
    return [hue(lifted(87, x, z, 1, lambda r, g, b: (g > r + 12) | ((b > r + 30) & (g > r - 20))), ROSE) for x, z in ((8, 7), (6, 10), (6, 17))]


def place(b, art, house, p):
    """What people left, where it stands, and what stops you"""
    def solid(x, z, w=1, h=1, e=255): p.event[z:z + h, x:x + w] = e
    def put(name, x, z, dx=0, dy=0, key='wood', flip=False): im = art[name]; b.put(key, im[:, ::-1] if flip else im, x * 16 + dx, z * 16 + dy)
    put('ladder', 23, 49, key='prop', dy=2); p.event[51, 22:25] = (255, 1, 255)
    for x, z in BEDS:
        near = (x, z) in ((5, 52), (8, 55)); put('bed', x, z, key='bed', dy=-14 * near); w = -(-art['bed'].shape[1] // 16); solid(x, z - near, w, 2, 40)      # those two clear of the near edge
    put('table', 18, 54); solid(18, 54, -(-art['table'].shape[1] // 16), 2, 41); put('pot', 22, 54); solid(22, 54, 1, 1, 41)
    for x, z in ((25, 52), (26, 53), (17, 40), (49, 25), (50, 25), (56, 28), (8, 26), (10, 26), (12, 26)): put('keg', x, z); solid(x, z)
    for x, z in ((47, 27), (55, 24)): put('crate', x, z, dy=16 * 3 - art['crate'].shape[0] - 18); solid(x, z + 1, 2, 1)
    solid(55, 25, 2, 1, 45)                                               # what they could not carry
    put('barrow', 53, 29); solid(53, 29, 3, 1); solid(53, 30, 2, 1); put('barrow', 28, 53); solid(28, 53, 3, 1); solid(28, 54, 2, 1)
    put('pick', 40, 40); put('pick', 54, 6)
    put('letters', 9, 21, 3, 1, key='salt'); p.event[22, 9:12] = 42; put('days', 18, 24, 0, 3, key='salt'); p.event[25, 18:21] = 43
    put('fallen', 50, 3, key='prop'); solid(50, 4, 5, 2, 44)
    small, bits = spikes(), shards()
    from scipy.ndimage import label
    walls = {(x + k, z + j) for x, z, w, h, *_ in spans(M).values() for k in range(w) for j in range(h)}
    parts = lambda ev: label(np.array([[ev[z, x] == 0 or (x, z) in walls for x in range(W)] for z in range(H)]))[1]       # each plug counted as open
    def fits(cells):
        ev = p.event.copy()
        if any(ev[z, x] for x, z in cells): return False
        n = parts(ev)
        for x, z in cells: ev[z, x] = 255
        return parts(ev) == n and all((ev[z, max(0, x - 6):x + 7] == 0).sum() >= 2 or (ev[z - 1, x - 2:x + 3] == 0).sum() >= 2 for x, z in cells)
    for i, (x, z) in enumerate(CRYSTALS):
        if not fits([(x, z)]): print('no room at', x, z); continue
        im = small[i % len(small)]; b.put('salt', im, x * 16, (z + 1) * 16 - im.shape[0]); solid(x, z)
        if i % 2 and fits([(x + 1, z)]): im = bits[i % len(bits)]; b.put('salt', im, x * 16 + 16, (z + 1) * 16 - im.shape[0]); solid(x + 1, z)
    for x, z in ((24, 51), (5, 27), (15, 25), (47, 25), (58, 28), (48, 6), (27, 16)):
        near = sorted(((x + i, z + j) for i in range(-3, 4) for j in range(-3, 4)), key=lambda q: abs(q[0] - x) + abs(q[1] - z))      # its light needs squares with nothing else over people
        dark = lambda q: all(p.metatiles[int(v)] in ((0, 0, 0, 0), p.metatiles[p.blank]) for v in p.art[1][q[1] - 1:q[1] + 2, q[0] - 1:q[0] + 2].ravel())
        x, z = next(q for q in near if p.event[q[1], q[0]] == 0 and dark(q)); print('lamp', x, z)
        b.put('wood', art['lamp'], x * 16 + 8 - art['lamp'].shape[1] // 2, z * 16); b.light(house, 25, 20, 3, 3, x - 1, z - 1); solid(x, z)


def build():
    m = plan(); keep = Path('/tmp/salt_vein_pick.npz'); key = wanted(m)
    old = np.load(keep) if keep.exists() else None                                                       # the choosing takes minutes; the last one is kept
    if old is not None and (old['goal'] == key).all(): S, at = sources(), old['at']
    else:
        S, spots, pick, goal = lay(m); at = np.array(spots)[pick]; np.savez(keep, goal=key, at=at)
    at = at.copy(); at[38:42, 43], at[38:42, 44] = at[37:41, 20].copy(), at[37:41, 21].copy()              # one corner the choosing left open, closed like its neighbour
    F = lambda q: m[max(0, q[0] - 1):q[0] + 2, max(0, q[1] - 1):q[1] + 2].all()
    clean = lambda q: S[at[q][0]][4][at[q][1], at[q][2]] > .9995
    for q in [q for q in np.ndindex(H, W) if F(q) and not clean(q)]: at[q] = at[min((v for v in np.ndindex(H, W) if F(v) and clean(v)), key=lambda v: abs(v[0] - q[0]) + abs(v[1] - q[1]))]
    out = Room(162, 0, 0, W, H, colour, sun=()); stone = np.zeros((H, W), bool)
    for z, x in np.ndindex(H, W):
        si, a, b = at[z, x]; p = S[si][0]; stone[z, x] = S[si][4][a, b] < .62
        for l in range(3): out.art[l][z, x] = out.metatile(p.metatiles[int(p.art[l][a, b])])
    # The source keeps its near edges on the layer that lies over people. Ours is for lamplight, which is added to what is under it: they go one down.
    none, both = ((0, 0, 0, 0), out.metatiles[out.blank]), 0
    for z, x in np.ndindex(H, W):
        if out.metatiles[int(out.art[1][z, x])] in none: continue
        if out.metatiles[int(out.art[2][z, x])] in none:
            top = out.metatiles[int(out.art[1][z, x])]; out.art[2][z, x] = out.metatile(tuple(e + (out.header[8] - out.header[9]) * 512 if e else 0 for e in top)); 
        else: both += 1
        out.art[1][z, x] = out.blank
    print('squares with two things over the floor', both, 'sheets', out.header[7:10])
    out.event = np.where(m & ~stone, 0, 255); out.shape = np.full((H, W), out.level(0)); out.header[5:7] = 1, 2; furnish(out, m); out.shape[(out.event >= 40) & (out.event < 60)] = out.level(16); return out, m                 # looked at, not walked on


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args(); p, m = build()
    if args.png: R.picture(p, args.png, 1)
    if args.write: print(p.write(ART, NAME, 'Our own plan in the Lost Age\'s rock: tools/ashfall_devkit/map_factory/salt_vein.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))
