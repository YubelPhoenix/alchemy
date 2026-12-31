"""Halls out of the Lost Age's three great kinds of masonry, on any plan of squares: the temple of the stone heads (map 183), the palace (191) and the old blue brick (198). A plan is letters: ' ' is
rock, anything else is floor. Between two floors a gap of two or three squares is a ledge; a longer one is a wall three squares high with nothing behind it. A gate is the same plan with other letters:
its opened squares are laid out under the map and a script copies them in."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
import deepberth as D
import last_quays as L
from cinderpost import art, recolour, over
from tla_pieces import Canvas, pack, MAPS

ALL = (0, 1, 2)
# each: the wall's three rows, its two-row ledge, the strip on its left and right, the rim below a floor, and the floors
KINDS = {
    'temple': dict(m=183, wall=((10, 2), (10, 3), (10, 4)), ledge=((9, 7), (9, 8)), wide=2, left=(5, 5, 5), right=(21, 5, 5), rim=(9, 12, 2), floor=dict(light=(20, 7, 1, 2), grey=(9, 10, 1, 2), deep=(12, 10, 2, 2)), post=(9, 3, 8)),
    'palace': dict(m=191, wall=((8, 20), (8, 21), (8, 24)), ledge=((8, 23), (8, 24)), wide=1, left=(2, 29, 1), right=(33, 29, 1), rim=(5, 30, 2), floor=dict(light=(13, 29, 2, 2)), post=None),
    'brick': dict(m=198, wall=((2, 1), (2, 2), (2, 3)), ledge=((4, 6), (4, 7)), wide=2, left=(1, 6, 6), right=(21, 6, 6), rim=(3, 17, 4), floor=dict(light=(11, 11, 1, 1), grey=(8, 15, 1, 2)), post=(8, 3, 8)),
}


class Hall:
    def __init__(s, kind, plan, colour=lambda h, l, q: (h, l, q), floors=None, ground=None):
        s.k = KINDS[kind]; s.plan = [r.ljust(max(map(len, plan))) for r in plan]; s.H, s.W = len(s.plan), len(s.plan[0]); s.c = np.array([list(r) for r in s.plan]); s.f = s.c != ' '; s.colour = colour; s.ground = ground or colour
        s.low = np.zeros((s.H * 16, s.W * 16, 4), np.uint8); s.low[:] = (0, 0, 0, 255); s.high = np.zeros_like(s.low); s.ev = np.where(s.f, 0, 255); s.shape = {}; s.stuff = []; s.floors = floors or {}
    def a(s, x, z, w=1, h=1, layers=ALL): return recolour(art(s.k['m'], (x, z, x + w, z + h), layers), s.colour)
    def put(s, x, z, q): over(s.low, q, int(x * 16), int(z * 16))
    def F(s, x, z): return 0 <= x < s.W and 0 <= z < s.H and s.f[z, x]
    def down(s, x, z):
        """how many squares below this rock the floor begins, 1 to 3, or 0"""
        if s.F(x, z): return 0
        for d in (1, 2, 3):
            if z + d < s.H and s.F(x, z + d): return d
        return 0
    def lay(s):
        k = s.k
        for z in range(s.H):
            for x in range(s.W):
                if s.F(x, z):
                    name = s.floors.get(s.c[z, x], 'light'); X, Z, w, h = k['floor'][name if isinstance(name, str) else name[0]]; q = recolour(art(k['m'], (X + x % w, Z + z % h, X + x % w + 1, Z + z % h + 1), ALL), s.ground if isinstance(name, str) else name[1]); s.put(x, z, q); continue
                d = s.down(x, z); up = s.F(x, z - 1)
                if d:
                    gap = d
                    while s.H > 0 and z - (gap - d) - 1 >= 0 and not s.F(x, z - (gap - d) - 1) and gap < 9: gap += 1
                    above = z - (gap - d) - 1 >= 0 and gap < 4
                    if above and gap <= 2: q = s.a(k['ledge'][2 - d][0] + x % k['wide'], k['ledge'][2 - d][1])
                    elif above and d == 3: q = s.a(k['ledge'][0][0] + x % k['wide'], k['ledge'][0][1])
                    else: q = s.a(k['wall'][3 - d][0] + x % k['wide'], k['wall'][3 - d][1])
                    s.put(x, z, q)
                    if k['post']:
                        X, Z, n = k['post']; p = s.a(X, Z)[:, :n]
                        if d < 3 or above:
                            if s.F(x - 1, z): s.put(x, z, p)
                            if s.F(x + 1, z): s.put(x + 1 - n / 16, z, p[:, ::-1])
                    continue
                e, w = s.F(x + 1, z) or s.down(x + 1, z), s.F(x - 1, z) or s.down(x - 1, z)
                if up: s.put(x, z, s.a(k['rim'][0] + x % k['rim'][2], k['rim'][1]))
                if e: s.put(x, z, s.a(k['left'][0], k['left'][1] + z % k['left'][2]))
                if w: s.put(x, z, s.a(k['right'][0], k['right'][1] + z % k['right'][2]))
                if not (up or e or w):
                    if s.F(x + 1, z - 1): s.put(x + .5, z, s.a(k['rim'][0], k['rim'][1])[:, :8])
                    if s.F(x - 1, z - 1): s.put(x, z, s.a(k['rim'][0], k['rim'][1])[:, 8:])
        up = np.zeros((s.H * 16, s.W * 16), bool); up[:] = np.kron(~s.f, np.ones((16, 16), bool)); fl = ~up      # a wall throws its shade on the floor under it, and to the right
        sh = np.zeros_like(up); sh[5:] |= up[:-5]; sh |= up; e = np.zeros_like(up); e[:, 4:] |= up[:, :-4]; k_ = fl & (sh | e); s.low[k_, :3] = (s.low[k_, :3] * .74).astype(np.uint8) & 248; return s
    def solid(s, x, z, w=1, h=1, v=255):
        s.ev[z:z + h, x:x + w] = v
        if v != 255:
            for j in range(h):
                for i in range(w): s.shape[z + j, x + i] = (0, 4, 0, 0)                       # examined, and too high to step on
    def stand(s, x, z, q, w=None, deep=1, v=255, shade=True):
        """a thing whose foot is on row z, over people who stand behind it"""
        s.stuff.append((z + 1, x, z + 1 - q.shape[0] / 16, q, shade)); w = w or (q.shape[1] + 15) // 16; X = int(x); assert (s.ev[z - deep + 1:z + 1, X:X + w] == 0).all(), ('no room', x, z); s.solid(X, z - deep + 1, w, deep, v)
    def flat(s, x, z, q): over(s.low, q, int(x * 16), int(z * 16))
    def rug(s, x0, z0, x1, z1, colour, m=(191, (17, 26, 19, 36))):
        """the palace's long carpet, squares x0..x1 by z0..z1"""
        a = art(m[0], m[1])[7:-9]; a = recolour(a, colour); h, w = (z1 - z0 + 1) * 16, (x1 - x0 + 1) * 16; mid = a[24:-24]; mid = np.concatenate([mid[:16]] * (h // 16 + 1))[:h - 32]; b = np.concatenate([a[:16], mid, a[-16:]]) if h >= 32 else a[:h]
        c = [b[:, :12]] + [b[:, 12:20]] * ((w - 24) // 8) + [b[:, 20:]]; s.flat(x0, z0, np.concatenate(c, 1))
    def finish(s):
        for _, x, z, q, shade in s.stuff:
            if not shade: continue
            t = np.zeros_like(s.low); g = q.copy(); g[:max(0, q.shape[0] - 14)] = 0; over(t, g, int(x * 16) + 4, int(z * 16) + 2); k = (t[..., 3] > 0) & np.kron(s.f, np.ones((16, 16), bool)); s.low[k, :3] = (s.low[k, :3] * .66).astype(np.uint8) & 248
        for _, x, z, q, _ in sorted(s.stuff, key=lambda t: t[0]): over(s.high, q, int(x * 16), int(z * 16))
        return s
    def reach(s, at):
        seen, todo = {at}, [at]
        while todo:
            x, z = todo.pop()
            for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if q not in seen and 0 <= q[0] < s.W and 0 <= q[1] < s.H and s.ev[q[1], q[0]] != 255 and q not in s.shape: seen.add(q); todo.append(q)
        return seen


_kit = []


def palace(x, z, w, h, layers=(2,), colour=None):
    """furniture and carvings of the original palace (castle_dress.py), by their squares there"""
    import castle_dress as C
    if not _kit: _kit.append(C.Kit(C.viewer.Project(str(C.ROOT))))
    K = _kit[0]; d = K.d; pal = np.array(d['palette']).reshape(-1, 16, 3).astype(np.uint8); o = np.zeros((h * 16, w * 16, 4), np.uint8)
    for l in layers:
        for j in range(h):
            for i in range(w):
                for q, e in enumerate(K.q(l, x + i, z + j) or ()):
                    p = np.array(C.viewer.tile_pixels(d['art'], d['header'][7 + l] * 512 + (e & 1023), e)).reshape(8, 8); t = o[j * 16 + q // 2 * 8:j * 16 + q // 2 * 8 + 8, i * 16 + q % 2 * 8:i * 16 + q % 2 * 8 + 8]; t[p > 0, :3] = pal[e >> 12][p[p > 0]]; t[p > 0, 3] = 255
    return recolour(o, colour) if colour else o


def trim(a):
    y = np.nonzero(a[..., 3].any(1))[0]; return a[y[0]:y[-1] + 1]


TOMB, THRONE, FLOWERS, LAMP, SHELF, URN, BARREL, WOOD, STOOL, TABLE, BED, VASE = (9, 47, 2, 3), (12, 41, 2, 2), (10, 45, 1, 1), (40, 19, 2, 2), (6, 1, 2, 3), (29, 5, 1, 1), (29, 9, 1, 1), (3, 61, 1, 1), (25, 11, 1, 1), (24, 9, 3, 2), (8, 4, 3, 3), (30, 19, 1, 2)


def cut(m, box, keep, layers=ALL):
    a = art(m, box, layers).copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); a[~keep(r, g, b)] = 0; return a


def water(h, letters, colour, m=191, box=(8, 27, 12, 28), depth=7, side=.42):
    """still water, a little below the floor round it"""
    k = np.kron(np.isin(h.c, list(letters)), np.ones((16, 16), bool)); q = recolour(art(m, box), colour); t = np.tile(q, (h.H * 16 // q.shape[0] + 1, h.W * 16 // q.shape[1] + 1, 1))[:h.H * 16, :h.W * 16]; h.low[k] = t[k]
    dep = np.zeros(k.shape, int)
    for y in range(k.shape[0]): dep[y] = np.where(k[y], (dep[y - 1] if y else 0) + 1, 0)
    w = k & (dep <= depth); f = np.roll(h.low, 16, 0); h.low[w, :3] = (h.low[np.clip(np.nonzero(w)[0] - dep[w], 0, None), np.nonzero(w)[1], :3] * side).astype(np.uint8) & 248; l = k & (dep == depth + 1); h.low[l, :3] = np.clip(h.low[l, :3].astype(int) + 56, 0, 248) & 248; h.ev[np.isin(h.c, list(letters))] = 255


def pit(h, letters, deep=26):
    """no floor: the edge of the stone, and then the dark"""
    k = np.kron(np.isin(h.c, list(letters)), np.ones((16, 16), bool)); dep = np.zeros(k.shape, int)
    for y in range(k.shape[0]): dep[y] = np.where(k[y], (dep[y - 1] if y else 0) + 1, 0)
    wall = np.zeros_like(h.low)
    for x in range(h.W):
        q = h.a(h.k['ledge'][0][0] + x % h.k['wide'], h.k['ledge'][0][1], 1, 2); wall[:32, x * 16:x * 16 + 16] = q
    h.low[k, :3] = (8, 4, 16); w = k & (dep <= deep); y, x = np.nonzero(w); f = np.ceil(np.clip(1.1 - dep[w] / deep, .1, 1) * 4) / 4; h.low[y, x, :3] = (wall[np.minimum(dep[w] - 1, 31), x, :3] * f[:, None]).astype(np.uint8) & 248; h.ev[np.isin(h.c, list(letters))] = 255


def hole(h, k, colour, deep=40, lip=(120, 112, 136), share=.30):
    """the floor is gone where `k` (dots) says: its broken edge, rock under it, and then the dark"""
    import cinderpost as C
    k = k & np.kron(h.ev != 255, np.ones((16, 16), bool)); rock = recolour(C.cliff(h.W * 16, h.H * 16), colour); dep = np.zeros(k.shape, int)
    for y in range(1, k.shape[0]): dep[y] = np.where(k[y], dep[y - 1] + 1, 0)
    h.low[k, :3] = (8, 4, 16); y, x = np.nonzero(k & (dep <= deep)); f = np.ceil(np.clip(1.0 - dep[y, x] / deep, .08, 1) * 4) / 4; h.low[y, x, :3] = (rock[dep[y, x] % 64, x, :3] * f[:, None]).astype(np.uint8) & 248; h.low[k & (dep <= 2), :3] = lip
    h.ev[k.reshape(h.H, 16, h.W, 16).mean((1, 3)) > share] = 255


class Plan:
    """squares by rectangles: later ones lie over earlier ones"""
    def __init__(p, W, H): p.g = np.full((H, W), ' ')
    def __call__(p, x0, x1, z0, z1, c='.'): p.g[z0:z1 + 1, x0:x1 + 1] = c; return p
    def rows(p): return [''.join(r) for r in p.g]


def main(build, name, label, doc, total=1400, gates=None, inc=None, at=None):
    """build(open) gives a Hall; gates: {name of the C function: (letters opened, (x, z, w, h))}"""
    p = argparse.ArgumentParser(description=doc); p.add_argument('--png'); p.add_argument('--draft', action='store_true'); p.add_argument('--write', action='store_true'); p.add_argument('--open', action='store_true'); a = p.parse_args(); gates = gates or {}
    s = build(()).finish(); o = {k: build((g,)).finish() for k, (g, _) in gates.items()}; every = build(tuple(g for g, _ in gates.values())).finish() if gates else s
    if at: r = every.reach(at); print('squares', len(r), 'shut off', sorted({(x, z) for z, x in np.argwhere(every.ev != 255)} - r - set((x, z) for z, x in every.shape))[:12])
    W, H = s.W, s.H; pad = max((b[3] for _, b in gates.values()), default=-1) + 1; low, high, ev, shape = (np.zeros(((H + pad) * 16, W * 16, 4), np.uint8), np.zeros(((H + pad) * 16, W * 16, 4), np.uint8), np.full((H + pad, W), 255), dict(s.shape)); low[..., 3] = 255
    def sunk(h): D.W, D.H = W, H; l, u = h.low.copy(), h.high.copy(); u[u[..., 3] == 0] = 0; e = h.ev.copy(); [e.__setitem__(k, 255) for k in h.shape]; D.sink(l, u, e); return l, u
    l0, h0 = sunk(s); low[:H * 16], high[:H * 16], ev[:H] = l0, h0, s.ev; code = []; X = 0
    for k, (_, (x, z, w, h)) in gates.items():
        l, u = sunk(o[k]); d = (l != l0).any(-1) | (u != h0).any(-1); d[z * 16:(z + h) * 16, x * 16:(x + w) * 16] = 0; assert not d.any(), (k, 'reaches past its box', [(int(q[1]) // 16, int(q[0]) // 16) for q in np.argwhere(d)[::400]])
        low[(H + 1) * 16:(H + 1 + h) * 16, X * 16:(X + w) * 16] = l[z * 16:(z + h) * 16, x * 16:(x + w) * 16]; high[(H + 1) * 16:(H + 1 + h) * 16, X * 16:(X + w) * 16] = u[z * 16:(z + h) * 16, x * 16:(x + w) * 16]; ev[H + 1:H + 1 + h, X:X + w] = o[k].ev[z:z + h, x:x + w]
        code.append('static void %s(void) {\n  MapGrid_CopyCells(%d, %d, %d, %d, %d, %d);\n  MapGrid_CopyCells(%d, %d, %d, %d, %d, %d);\n}\n' % (k, X, H + 1, w, h, x, z, X + W, H + 1, w, h, x + W, z)); X += w + 1; assert X <= W + 1
    assert H + pad <= 64 and W <= 64
    if a.draft:
        q = every if a.open else s; im = q.low.copy(); over(im, q.high, 0, 0); im = im[..., :3]; Image.fromarray(im).resize((W * 32, H * 32), 0).save(a.png); D.W, D.H = W, H; D.overlay(im, q.ev, a.png.replace('.png', '_walk.png'), 1); return
    D.W, D.H = W, H + pad; L.W, L.H = W, H + pad; low, high = D.balance(low, high, total); c = Canvas(W, H + pad); c.event = ev; c.tiles = D.tiles(low, high, 13)
    for (z, x), v in shape.items(): c.shape[z][x] = v
    if a.png: im = D.picture(c, np.zeros(((H + pad) * 16, W * 16, 3), np.uint8)); Image.fromarray(im).resize((W * 32, (H + pad) * 32), 0).save(a.png)
    if a.write:
        print(pack(c, name, label, 'Our own place, in the masonry of the Lost Age: tools/ashfall_devkit/map_factory/' + Path(__import__('sys').argv[0]).name, (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), split=True))
        if pad: q = MAPS / name / 'map.s'; t = q.read_text(); b = f'map_header 0, 0, {W * 2}, {(H + pad) * 2},'; assert b in t; q.write_text(t.replace(b, f'map_header 0, 0, {W * 2}, {H * 2},'))
        if inc: q = MAPS.parent / 'scene' / inc; q.write_text('/* Generated by %s: what opens there. Grid cells. */\n%s' % (Path(__import__('sys').argv[0]).name, ''.join(code)))
