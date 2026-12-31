#!/usr/bin/env python3
"""Dunrath Citadel, where Varethia keeps the people it has locked up. Floor 1 is the yard between the gate and the keep, under the open sky; floor 2 the hall of rolls, with a wooden floor and shelves in
rows; floor 3 the cells, with the wall walk over them where the moon can be seen. People, walks and the three things that open stand where the scripts want them.
`dunrath_halls.py 1|2|3 [--png OUT.png] [--draft [--open]] [--write]`"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
import nereth_backdrop as N
import old_hall as O
import stone_halls as S
from cinderpost import art, recolour, over, far
from town_forge import view
from hollow_halls import rubble, weeds

W, H = 52, 44


def night(h, l, s): return (.64, min(.80, l * .82), .17) if l > .05 else (0, 0, 0)          # the walls out of doors
def paved(h, l, s): return (.66, l * .60, .16)
def warm(h, l, s): return (.085, min(.80, l * .78), .20) if l > .05 else (0, 0, 0)           # by lamplight
def cell(h, l, s): return (.56, min(.80, l * .78), .20) if l > .05 else (0, 0, 0)
def cellfloor(h, l, s): return (.58, l * .52, .14)
def wine(h, l, s): return (.965, l * .60, .60)
def green(h, l, s): return (.36, l * .52, .34)
def iron(h, l, s): return (.60, l * .80, .12)
def wood(h, l, s): return (.075, min(.8, l * .84), min(s, .46))


def steps(h, x, z, n, w, k=.72, hue=.62):
    for j in range(n): h.put(x, z + j, O.steps(lambda a, l, s: (hue, l * k, .14), w))


def bars(h, x0, x1, z):
    """iron across squares x0 to x1, its foot on row z, with a door in the middle that is locked"""
    a = view(19)[136:175].copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); a[(r > b + 8)] = 0; a = recolour(a, iron); n = (x1 - x0 + 1) * 16; left, door, right = a[:, 40:64], a[:, 62:82], a[:, 80:96]
    side = (n - 20) // 2; rep = np.concatenate([a[:, 40:56]] * (side // 16 + 2), 1); q = np.concatenate([rep[:, :side], door, rep[:, :n - 20 - side]], 1); h.stand(x0, z, q, x1 - x0 + 1, 1, shade=False)


def straw(h, *at):
    a = view(19)[118:138, 47:80].copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); a[~((r > 104) & (r > b + 30) & (g > 84))] = 0; a = S.D.lone(a); a = recolour(a, lambda h_, l, s: (h_, l * .82, s * .7))
    for x, z in at: h.flat(x, z, a)


def store(h, *at):
    q = {'barrel': recolour(S.palace(*S.BARREL), wood), 'wood': recolour(S.palace(*S.WOOD), wood), 'urn': recolour(S.palace(*S.URN), iron), 'stool': recolour(S.palace(*S.STOOL), wood), 'table': recolour(S.palace(*S.TABLE), wood), 'crate': recolour(S.L.item(S.D.CRATE), wood), 'crates': recolour(S.L.item(S.D.CRATES), wood), 'shelf': recolour(S.palace(*S.SHELF), lambda a, l, s: wood(a, l, s) if a < .2 else (a, l * .8, s * .5)), 'bed': recolour(S.palace(*S.BED), lambda a, l, s: wood(a, l, s) if s > .5 and l < .7 else (.60, l * .72, .14))}
    one = S.trim(q['crate']); pile = np.zeros((one.shape[0] * 2 - 5, one.shape[1] * 2, 4), np.uint8); over_(pile, one, one.shape[1] // 2, 0); over_(pile, one, 0, one.shape[0] - 5); over_(pile, one, one.shape[1], one.shape[0] - 5); q['crates'] = pile
    for k, x, z in at:
        a = S.trim(q[k]); d = {'table': 2, 'bed': 3, 'crates': 1}.get(k, 1); w = (a.shape[1] + 7) // 16
        if (h.ev[z - d + 1:z + 1, int(x):int(x) + w] == 0).all(): h.stand(x, z, a, w, d)
        else: print('no room for', k, x, z)


def fires(h, *at):
    """an iron bowl on a foot, burning"""
    lamp = S.palace(*S.LAMP); foot = recolour(O.post(lambda a, l, s: (a, l, s)), iron)[-22:]
    for x, z in at:
        q = np.zeros((44, 32, 4), np.uint8); over_(q, foot, (32 - foot.shape[1]) // 2, 22); over_(q, S.trim(lamp), 0, 4); h.stuff.append((z + 1, x - .5, z + 1 - 44 / 16, q, True)); assert h.ev[z, x] == 0, (x, z); h.solid(x, z)


def over_(a, b, x, y): k = b[..., 3] > 0; a[y:y + b.shape[0], x:x + b.shape[1]][k] = b[k]


def tops(h, colour, thick=3, dark=(16, 12, 32)):
    """out of doors a wall has a top that can be seen: laid stone, teeth along its outer edge, and the night beyond"""
    a = recolour(art(189, (17, 22, 18, 24)), colour); t = np.tile(a, (h.H // 2 + 1, h.W, 1))[:h.H * 16]; built = (h.low[..., :3].max(-1) > 0) | np.kron(h.f, np.ones((16, 16), bool)); d = distance_transform_edt(~built); on = ~built & (d < thick * 16); h.low[on] = t[on]
    e = on & (d < 2); h.low[e, :3] = (h.low[e, :3] * .5).astype(np.uint8) & 248; Z, X = np.mgrid[:h.H * 16, :h.W * 16]; teeth = on & (d > thick * 16 - 11) & (((X // 12) + (Z // 12)) % 2 == 0); h.low[teeth, :3] = np.clip(h.low[teeth, :3] * 1.22 + 8, 0, 240).astype(np.uint8) & 248
    gap = on & (d > thick * 16 - 11) & ~teeth; h.low[gap, :3] = (h.low[gap, :3] * .42).astype(np.uint8) & 248; h.low[~built & ~on, :3] = dark


def yard(open_):
    S.D.W, S.D.H = W, H; p = S.Plan(W, H); p(23, 27, 37, 43); p(4, 47, 14, 36); p(8, 43, 12, 14); p(25, 28, 4, 12)
    h = S.Hall('brick', p.rows(), night, ground=paved).lay(); Z, X = np.mgrid[:H * 16, :W * 16] / 16; rng = np.random.default_rng(8); nz = lambda q, r=rng: (lambda a: a / a.std())(gaussian_filter(r.standard_normal((H * 16, W * 16)), q)); n1, n2 = nz(16), nz(3); fl = np.kron(h.f, np.ones((16, 16), bool))
    face = np.concatenate([h.a(2, 2, 2), h.a(2, 3, 2)])                     # the keep's front goes up past the wall of the yard
    for x in range(16, 38):
        if 25 <= x <= 28: continue
        for z in range(5, 11 if 8 <= x <= 43 else 13): h.put(x, z, h.a(2 + x % 2, 2 + z % 2))
        h.put(x, 4, h.a(2 + x % 2, 1))
    steps(h, 25, 5, 8, 4); h.put(26, 1, S.palace(32, 15, 2, 3, (0, 1), lambda a, l, s: wood(a, l, s) if s > .5 else night(a, l, s))); h.ev[3, 26:28] = 2; h.f[3, 26:28] = True
    for x in (17, 21, 31, 35): h.put(x, 5, S.palace(12, 1, 2, 3, (0,), lambda a, l, s: night(a, l * .9, s)))
    for x, z in ((23, 7), (29, 7), (19, 6), (33, 6)): h.flat(x, z, S.palace(*S.LAMP))
    way = ((27, 12), (27, 20), (25.4, 30), (25.4, 44)); cross = ((8, 22), (18, 21), (27, 21), (36, 22), (44, 21)); trod = far(X, Z, (way, cross)) + n1 * .22 + n2 * .05 < 1.7
    grass = np.tile(recolour(art(204, (28, 10, 29, 11), (0,)), lambda a, l, s: (.73, l * .50, .22)), (H, W, 1)); earth = np.tile(recolour(art(204, (2, 24, 4, 25), (0,)), lambda a, l, s: (.68, l * .50, .15)), (H, W // 2, 1)); out = fl & (Z >= 14)
    weed = out & ~trod & (n1 + n2 * .42 > .55); h.low[weed] = grass[weed]; e = weed & (distance_transform_edt(weed) < 2); h.low[e, :3] = (h.low[e, :3] * .78).astype(np.uint8) & 248; dirt = out & trod & (n1 * .6 + n2 * .2 > .1); h.low[dirt] = earth[dirt]
    tops(h, lambda a, l, s: (.66, l * .56, .16))
    well = view(17)[384:416, 111:145].copy(); r, g, b = (well[..., i].astype(int) for i in range(3)); well[g > b + 20] = 0; well = recolour(S.D.lone(well), lambda a, l, s: (.64, l * .92, .2)); h.stand(12, 27, well, 2, 2)
    # sheds against the walls: a stone roof on columns, and what is kept under it
    roof = art(189, (17, 25, 22, 28)); roof = roof.copy(); shed = recolour(roof, lambda a, l, s: (.66, min(.8, l * .80), .16)); 
    for x, z in ((4, 14), (43, 14), (4, 31), (43, 31)):
        q = np.concatenate([shed[:, :80]], 1); n = 4 if x > 40 else 4; q = q[:, :n * 16 + 16]; h.stuff.append((z + 3, x, z, q, False)); h.solid(x, z, 5, 2)
        for i in (0, 2, 4): h.solid(x + i, z + 2)
    store(h, ('crates', 9, 16), ('barrel', 11, 16), ('crate', 10, 17), ('barrel', 4, 18), ('barrel', 5, 18), ('wood', 4, 20), ('wood', 5, 20), ('wood', 4, 21), ('barrel', 47, 18), ('crate', 46, 18), ('crates', 40, 16), ('barrel', 42, 16), ('urn', 16, 27), ('barrel', 47, 28), ('barrel', 47, 29), ('wood', 46, 29),
          ('table', 30, 33), ('stool', 29, 33), ('stool', 33, 33), ('urn', 34, 32), ('crates', 9, 35), ('barrel', 11, 35), ('crate', 41, 35), ('barrel', 42, 34), ('barrel', 20, 35), ('wood', 21, 36), ('urn', 9, 13), ('urn', 42, 13))
    weeds(h, (10, 21), (15, 34), (21, 24), (33, 27), (37, 33), (44, 23), (35, 17), (7, 26), (31, 35), (40, 34), (30, 22), (19, 29), (13, 23), (42, 20), (24, 17), (36, 35))
    fires(h, (20, 14), (33, 14), (21, 33), (31, 28), (16, 21), (38, 23))
    st = S.cut(191, (15, 31, 16, 33), lambda r, g, b: g > r)
    for x, z in ((23, 13), (30, 13)): h.stand(x, z, recolour(st, lambda a, l, s: (.62, min(.84, l * 1.2 + .04), .12)))
    straw(h, (38, 29), (41, 30), (38, 32), (40.4, 27)); rubble(h, ('one', 7, 24), ('two', 14, 32), ('one', 36, 18), ('one', 45, 24), ('stack', 6, 28), ('one', 18, 17), ('two', 34, 25))
    # where they drill: a ring trodden into the ground, and posts
    ring = np.abs(np.hypot(X - 39.5, (Z - 28.4) * 1.1) - 4.2) < .16; post = recolour(O.post(lambda a, l, s: (a, l, s)), wood)[-30:]
    for x, z in ((36, 30), (43, 27)): h.stand(x, z, post)
    h.ev[43] = 255
    return h


def planks(h, letters, colour):
    k = np.kron(np.isin(h.c, list(letters)), np.ones((16, 16), bool)); q = recolour(art(161, (11, 22, 13, 23), (0,)), colour); t = np.tile(q, (h.H, h.W // 2 + 1, 1))[:, :h.W * 16]; sh = np.ones(k.shape); up = np.kron(~h.f, np.ones((16, 16), bool)); s = np.zeros_like(up); s[5:] |= up[:-5]; s[:, 4:] |= up[:, :-4]; sh[s] = .74
    h.low[k, :3] = (t[k][:, :3] * sh[k][:, None]).astype(np.uint8) & 248


def rolls(open_):
    S.D.W, S.D.H = W, H; p = S.Plan(W, H); p(24, 27, 37, 43); p(5, 46, 21, 36, 'w'); p(10, 41, 37, 37, 'w'); p(18, 18, 18, 20, 'w'); p(14, 23, 11, 17, 'w'); p(4, 11, 9, 15, 'w'); p(9, 10, 16, 20, 'w'); p(38, 41, 9, 20); p(36, 43, 7, 12, 'w'); p(39, 40, 4, 6)
    h = S.Hall('temple', p.rows(), warm, ground=lambda a, l, s: (.09, l * .52, .16)).lay(); planks(h, 'w', lambda a, l, s: (.07, l * .74, .40))
    steps(h, 38, 13, 8, 4, .66, .09); h.put(39, 1, S.palace(32, 15, 2, 3, (0, 1), lambda a, l, s: wood(a, l, s) if s > .5 else warm(a, l, s))); h.ev[3, 39:41] = 2; h.f[3, 39:41] = True
    h.rug(24, 24, 27, 39, green); h.rug(6, 11, 9, 14, wine); h.rug(38, 9, 41, 12, green)
    sh = recolour(S.palace(*S.SHELF), lambda a, l, s: wood(a, l, s) if a < .2 else (a, l * .8, s * .5))
    for z in (25, 29, 33):                                                # the rolls stand in rows
        for x in (8, 10, 12, 16, 18, 20): h.stand(x, z, sh, 2, 1)
    for x in (6, 8, 12, 14, 24, 26, 30, 32, 34): h.stand(x, 21, sh, 2, 1)
    store(h, ('table', 31, 26), ('stool', 32, 27), ('table', 37, 26), ('stool', 38, 27), ('table', 43, 26), ('stool', 44, 27), ('table', 31, 31), ('stool', 32, 32), ('table', 37, 31), ('stool', 38, 32), ('table', 43, 31), ('stool', 44, 32), ('urn', 46, 21), ('urn', 5, 36), ('urn', 46, 36), ('crates', 43, 36), ('barrel', 41, 37), ('crate', 6, 36), ('urn', 23, 11), ('urn', 4, 9), ('urn', 4, 15), ('barrel', 11, 9), ('barrel', 11, 10), ('stool', 5, 10), ('barrel', 43, 7), ('urn', 36, 12), ('stool', 17, 15), ('crate', 14, 17), ('crates', 21, 17), ('urn', 36, 7))
    h.stand(20, 14, recolour(S.palace(*S.TABLE), wood), 3, 2, 200)
    for x in (14, 16, 20, 22): h.stand(x, 11, sh, 2, 1) if h.ev[11, x] == 0 and h.ev[11, x + 1] == 0 else None
    col = lambda b=0: O.column(lambda a, l, s: (.09, min(.80, l * .80), .14), b)
    for x, z in ((22, 26), (22, 32), (29, 26), (29, 32)): h.stand(x, z, col(), 1)
    for x, z in ((6.2, 6.4), (16, 8.4), (28, 18.4), (36, 18.4), (43.2, 18.4), (20.4, 18.4), (37, 4.4), (42, 4.4), (11.4, 18.4)): h.flat(x, z, S.palace(*S.LAMP))
    h.ev[43, 24:28] = 1; return h


def cells(open_):
    S.D.W, S.D.H = W, H; p = S.Plan(W, H); p(24, 27, 38, 43); p(7, 46, 34, 38); p(36, 46, 27, 38); p(30, 34, 27, 32, 'c'); p(23, 27, 28, 32, 'c'); p(17, 21, 28, 32, 'c'); p(11, 15, 28, 32, 'c'); p(3, 13, 18, 24); p(4, 11, 17, 24); p(5, 8, 25, 36); p(14, 46, 17, 21); p(41, 44, 22, 27)
    for a, b in ((11, 15), (17, 21), (23, 27), (30, 34)): p(a, b, 33, 33, 'c')
    p(35, 35, 30, 32)
    if 'p' in open_: p(32, 33, 22, 26)
    h = S.Hall('brick', p.rows(), cell, ground=cellfloor).lay(); steps(h, 5, 27, 6, 4, .66, .56); steps(h, 41, 22, 4, 4, .66, .56)
    if 'p' in open_: steps(h, 32, 22, 4, 2, .60, .56)
    # the sky over the wall walk
    hi = 17 * 16; sky = np.zeros((14 * 16, W * 16, 4), np.uint8); a = art(88, (28, 0, 36, 14), S.ALL); a = np.tile(a, (1, W // 8 + 1, 1))[:, :W * 16]; sky[:] = recolour(a, lambda h_, l, s: (.745, l * .52, .42 * min(1, s + .2))); wide = art(88, (26, 0, 40, 6), S.ALL)
    sk = recolour(np.concatenate([wide, wide[:, ::-1]], 1), lambda h_, l, s: (.745, l * .52, .42 * min(1, s + .2))); sky[16:88] = np.tile(sk, (1, 3, 1))[16:88, 20:20 + W * 16]; sky[:16] = sky[16:17]
    N.MOON = 78; m = np.clip(N.moon(), 0, 248).astype(np.uint8) & 248; yy, xx = np.mgrid[:78, :78]; d = np.hypot(xx - 38.5, yy - 38.5); mx, my = 29 * 16, 4; box = sky[my:my + 78, mx:mx + 78]; m = (m * .62 + m.mean(-1, keepdims=True) * .38).astype(np.uint8) & 248; box[d < 38.6, :3] = m[d < 38.6]
    yy, xx = np.mgrid[:sky.shape[0], :W * 16]; q = np.hypot(xx - mx - 38.5, yy - my - 38.5); bay = np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16., (sky.shape[0] // 4, W * 4)); g = (q >= 38.6) & (q + bay * 10 < 56) & (yy < 90); sky[g, :3] = np.clip(sky[g, :3].astype(int) + (24, 16, 32), 0, 248) & 248
    run = np.zeros((H, W), bool); run[:14] = True; run[14:17, 47:] = run[14:17, :3] = True; k = np.kron(run, np.ones((16, 16), bool)); t = np.zeros_like(h.low); t[:14 * 16] = sky; t[14 * 16:17 * 16] = sky[-48:]; k &= h.low[..., :3].max(-1) == 0; h.low[k] = t[k]
    wl = h.a(4, 6, 2, 1); tooth = h.a(4, 6, 1, 1); cap = recolour(art(189, (18, 25, 19, 26)), lambda a_, l, s: cell(a_, l * .92, s))
    for x in range(14, 47):
        for z in (14, 15, 16): h.put(x, z, h.a(2 + x % 2, 1 + z - 14)) if False else None
        h.put(x, 15, cap); h.put(x, 16, h.a(2 + x % 2, 3)); h.low[14 * 16:15 * 16, x * 16:x * 16 + 16] = t[13 * 16:14 * 16, x * 16:x * 16 + 16]
        if x % 3 != 1: h.put(x, 14.25, cap[:12]); h.put(x, 14.75, h.a(2 + x % 2, 3)[-8:])
    h.ev[:17, 14:47] = 255
    if 'c' not in open_:
        h.stand(35, 32, recolour(S.palace(11, 4, 1, 3), wood), 1, 3)                       # timbers across the way in
    for a, b in ((11, 15), (17, 21), (23, 27), (30, 34)): bars(h, a, b, 33)
    straw(h, (12, 28.4), (18.6, 28.3), (24.4, 28.5), (31, 27.6)); store(h, ('urn', 15, 29), ('urn', 21, 32), ('urn', 23, 29), ('urn', 34, 27), ('stool', 17, 31), ('table', 42, 30), ('barrel', 46, 28), ('barrel', 46, 29), ('crates', 37, 28), ('wood', 46, 38), ('barrel', 45, 38), ('urn', 7, 38), ('barrel', 9, 38), ('barrel', 10, 38), ('crate', 12, 38), ('stool', 20, 36), ('urn', 39, 28))
    h.rug(5, 20, 10, 23, wine); store(h, ('shelf', 4, 17), ('shelf', 6, 17), ('table', 9, 18), ('stool', 9, 19), ('bed', 11, 21) if False else ('bed', 11, 24), ('urn', 3, 24), ('barrel', 13, 18), ('urn', 3, 18)); fires(h, (17, 21), (28, 21), (39, 21), (15, 36), (30, 36) if False else (22, 36), (39, 35))
    rubble(h, ('one', 19, 18), ('two', 36, 18), ('one', 24, 21), ('one', 45, 21))
    for x, z in ((6.2, 14.4), (10, 14.4), (39, 24.4), (45, 24.4), (13.4, 25.4), (25.2, 25.4)): h.flat(x, z, S.palace(*S.LAMP))
    h.ev[43, 24:28] = 1; return h


if __name__ == '__main__':
    n = sys.argv.pop(1); b = {'1': yard, '2': rolls, '3': cells}[n]; g = {'Northroad_DunrathCopyCell': ('c', (34, 28, 3, 6)), 'Northroad_DunrathCopyPassage': ('p', (30, 20, 6, 8))} if n == '3' else None
    S.main(b, 'fab_dunrath_citadel_f' + n, 'Field_FabDunrathCitadelF' + n, __doc__, 1440, g, 'dunrath_gates.inc' if g else None, (25, 41))
