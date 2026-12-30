#!/usr/bin/env python3
"""The Cathedral of the Unsetting Flame, its nave, drawn over cathedral_plan.py: every cell of the plan is three squares by three.

Our own place, from pieces of the Lost Age: the vaulted walls, windows, doors and floor of map 191, the ice of map 199. `cathedral.py --png OUT.png [--state N]`
Four pictures of it are kept on the map, and scene/cathedral.c copies cells from one to another:
  0  no light; mirrors as '/', ice in the doors        1  light from west to east; mirrors as '/', lit
  2  light from north to south; mirrors as '\\\\', lit     3  no light; mirrors as '\\\\', the ice gone, the great door open; and on bare floor both lights crossing"""
import argparse
import numpy as np
from PIL import Image
import deepberth as D
import cathedral_plan as P

NAVE = P.Nave(P.PLAN); STAND, PIECES = {}, {}; CW, CH = NAVE.w, NAVE.h; W, H = CW * 3, CH * 3
art, recolour, over = D.art, D.recolour, D.over
C = 48
CHEST = (34, 28)                                                      # a square, in the south-east chapel


def stone(h, l, s):
    if .55 <= h < .80 and l < .62: return (.70, l * .52, .34)                          # trims: night blue
    if h > .80 or h < .1: return (.72, l * .5, .2)
    return (.62, l * .70, .16)


def floor(h, l, s): return (.76, .05 + l * .40, .30)
def wood(h, l, s): return (.06, l * .60, .42) if h < .2 else (.68, l * .60, .26)


def niche():
    a = recolour(art(191, (9, 22, 12, 25)), stone); return a


def wall(window=False):
    a = art(191, (4, 1, 5, 4)); a = np.concatenate([a] * 3, 1)
    if window: a[:, 14:35] = art(191, (6, 1, 8, 4))[:, :21]
    a = recolour(a, stone)
    if window:                                                          # tall glass with the night behind it
        q = a[22:42, 17:32]; m = q[..., :3].astype(int).sum(-1) > 380; q[m, :3] = (72, 104, 200); q[2:18:5, :, :3] = (40, 48, 104); q[:, 7:9, :3] = (40, 48, 104); q[3:6, 2:5, :3] = q[8:11, 10:13, :3] = (216, 168, 88)
    a[:12][a[:12, :, :3].sum(-1) < 40] = 0; a[..., 3] = 255; return a


def carpet():
    c = art(191, (17, 27, 19, 30)); c = np.concatenate([c[:, 1:19], c[:, 13:31]], 1); return recolour(c, lambda h, l, s: (.97, l * .62, .62) if h > .02 and l < .3 or h > .9 else (.02, l * .55, .66))


def dais(a):
    """three squares of raised stone for a thing to stand on"""
    b = np.zeros((C, C, 4), np.uint8); f = recolour(np.tile(art(191, (16, 24, 18, 26)), (2, 2, 1))[:C, :C], lambda h, l, s: (.68, l * .46, .14)); b[4:40, 3:45] = f[4:40, 3:45]; b[40:46, 3:45, :3] = (40, 36, 72); b[3:46, 3:45, 3] = 255
    b[3:5, 3:45, :3] = (160, 164, 208); b[4:40, 3:5, :3] = (120, 124, 176); b[4:40, 43:45, :3] = (64, 60, 112); b[39:41, 3:45, :3] = (136, 140, 192); a[b[..., 3] > 0] = b[b[..., 3] > 0]


def mirror(a, kind, lit):
    dais(a); up = kind == '/'; glass, edge, gold, dark = ((255, 248, 208), (255, 255, 248), (240, 184, 72), (136, 80, 40)) if lit else ((136, 152, 208), (216, 224, 248), (184, 136, 72), (88, 56, 48))
    for x in range(9, 39):
        y = 30 - (x - 9) * 14 // 29 if up else 16 + (x - 9) * 14 // 29; t = y - 17; a[t:t + 2, x, :3] = gold; a[t + 2:y - 1, x, :3] = glass; a[y - 1:y + 1, x, :3] = gold; a[y + 1:y + 3, x, :3] = dark
        if (x - 12) % 9 in (0, 1): a[t + 3:y - 3, x, :3] = edge
    for x in (9, 10, 37, 38): y = 30 - (x - 9) * 14 // 29 if up else 16 + (x - 9) * 14 // 29; a[y - 19:y + 5, x, :3] = gold


def ice(a):
    b = art(199, (19, 7, 21, 9)); b[:9, :14] = 0; c = b[..., :3].astype(int); b[(c.min(-1) > 176)] = 0; b = D.lone(b); b = recolour(b, lambda h, l, s: (.58, min(.86, l * 1.02), .5))
    for y in (-2, 7, 16):
        for x in (-3, 9, 21): over_(a, b, x + (3 if y == 7 else 0), y)


def over_(im, a, x, z):
    h, w = im.shape[:2]; x0, z0 = max(0, x), max(0, z); q = a[z0 - z:h - z, x0 - x:w - x]; t = im[z0:z0 + q.shape[0], x0:x0 + q.shape[1]]; m = q[..., 3] > 0; t[m] = q[m]


def grille(a):
    for x in range(2, 47, 6): a[8:40, x:x + 2, :3] = (56, 56, 80); a[8:40, x, :3] = (112, 116, 152); a[4:8, x:x + 1, :3] = (152, 156, 192)
    for y in (12, 34): a[y:y + 3, :, :3] = (56, 56, 80); a[y, :, :3] = (120, 124, 160)


def beam(a, way):
    """light on whatever is there: a pale middle and a softer edge"""
    f = a[..., :3].astype(int); v = np.abs(np.arange(C) - 23.5); k = np.select([v < 6, v < 10, v < 13], [3, 2, 1], 0); k = np.broadcast_to(k[:, None] if way == 'x' else k[None], (C, C)); to = np.array((255, 208, 96)); w = np.array([0, .30, .58, .84])[k][..., None]; mix = f * (1 - w) + to * w + (f - f.mean((0, 1))) * w * .5; m = (k == 3) & (f.sum(-1) > 480); mix[m] = (255, 244, 192); a[..., :3] = (np.clip(mix, 0, 248)).astype(int) & 248


def furniture():
    """{(cell x, cell z, square x, square z): what stands there}. Only on the corner squares of a cell, so that the light, and whoever walks, keep the middle of it:
    candles along the chapels' walls, the old kings on either side of the great door and of the way in, and winter flowers by the carpet."""
    g, out = NAVE.g, {}; wall_ = lambda x, z: g.get((x, z), '#') == '#'
    for (x, z), c in g.items():
        if c != '.' or z == 5: continue
        if wall_(x, z - 1) and x not in (4, 6, 8):
            for s in (0, 2):
                if x in (5, 7): out[x, z, s, 0] = 'king'
                elif (x + s // 2 + z) % 2: out[x, z, s, 0] = 'candles'
        if x == 5 and z != 3: out[x, z, 2, 2] = 'flowers'
        if x == 7 and z != 8: out[x, z, 0, 2] = 'flowers'
        if x in (1, 11) and wall_(x, z + 1): out[x, z, 0 if x == 1 else 2, 2] = 'bucket'
    return out


def pieces():
    from tla_import import Place
    from weighhouse import alone, piece
    f = Place(191, 0, 0, 64, 64); winter = lambda h, l, s: (.62, min(1, l * 1.0), .22) if h < .2 and l > .6 or h > .8 or s < .2 else (.50, l * .60, .30) if .2 < h < .5 else (.70, l * .55, .25)
    return {'king': recolour(alone(piece(f, 50, 23, 1, 4)), lambda h, l, s: (.62, min(1, l * 1.05 + .05), .24)), 'candles': recolour(alone(piece(f, 29, 3, 1, 4)), lambda h, l, s: (.13, min(1, l * 1.02), .9) if l > .68 else (.08, l * .75, .5)),
            'flowers': recolour(alone(piece(f, 16, 26, 1, 3)), winter), 'bucket': recolour(alone(piece(f, 20, 4, 1, 2)), wood)}


def compose(state):
    g = NAVE.g; low = np.zeros((H * 16, W * 16, 4), np.uint8); low[..., 3] = 255; low[..., :3] = (8, 8, 16); solid = lambda x, z: g.get((x, z), '#') == '#'; fl = recolour(np.tile(art(191, (9, 6, 10, 7)), (3, 3, 1)), floor); cell = lambda x, z: low[z * C:z * C + C, x * C:x * C + C]
    side = recolour(np.concatenate([art(191, (13, 5, 14, 8))], 0), stone)
    for (x, z), c in g.items():
        a = cell(x, z)
        if c == '#':
            if not solid(x, z + 1): a[:] = wall(z == 0 and x % 4 == 2 or z in (4, 6) and x in (1, 11))
            if not solid(x, z + 1) and (x, z) in ((5, 0), (7, 0), (5, 6), (7, 6), (5, 4), (7, 4)): n = niche(); m = n[..., 3] > 0; m[:14] = 0; a[m] = n[m]
            continue
        a[:] = fl
        if x == 6: a[:, 6:42] = carpet()
        if solid(x, z - 1) or g.get((x, z - 1)) == 'X': a[:5, :, :3] = (a[:5, :, :3] * .6).astype(np.uint8)
        for (X, Z, i, j), what in STAND.items():
            if (X, Z) == (x, z): q = PIECES[what]; over_(low, q, x * C + i * 16 + 8 - q.shape[1] // 2, z * C + j * 16 + 14 - q.shape[0])
        if c == '=':
            if state == 2: beam(a, 'z')
            grille(a); continue
        if c in '/\\\\': mirror(a, '/' if state in (0, 1) else '\\\\', state in (1, 2)); continue
        if c == 'L': dais(a); continue
        if c == 'X':
            a[:] = wall(); d = recolour(art(191, (4, 23, 7, 25)), wood); d[:, :5] = 0; d[:, 43:] = 0; b = a[16:48]; m = d[..., 3] > 0; b[m] = d[m]
            if state == 3: b[9:32, 16:33, :3] = (24, 16, 24); b[26:32, 16:33, :3] = (120, 88, 40)
            continue
        if c == '*' and state == 0: ice(a); continue
        if state in (1, 3) and not (c == '*' and state == 3): beam(a, 'x')
        if state in (2, 3) and not (c == '*' and state == 3): beam(a, 'z')
    for (x, z), c in g.items():                                          # the side walls' trim, laid on the wall
        if c != '#' or not solid(x, z + 1) and True: continue
        a = cell(x, z)
        if not solid(x + 1, z): a[:, 34:48] = side[:C, :14][:, ::-1]
        if not solid(x - 1, z): a[:, 0:14] = side[:C, :14]
        if not solid(x, z - 1): t = recolour(art(191, (8, 10, 9, 11)), stone)[:5]; a[:5] = np.concatenate([t] * 3, 1); a[..., 3] = 255
    a = cell(0, 5); a[:, :10, :3] = (255, 240, 176) if state in (0, 1, 2, 3) else 0                      # the window it comes in by
    low[..., 3] = 255; return low


def events(state):
    ev = np.full((H, W), 255)
    for (x, z), c in NAVE.g.items():
        q = np.s_[z * 3:z * 3 + 3, x * 3:x * 3 + 3]
        if c in '.S' or c == '*' and state: ev[q] = 0
        if c in '/\\\\': ev[q] = 60 + NAVE.mirrors.index((x, z))
    for (X, Z, i, j) in STAND: ev[Z * 3 + j, X * 3 + i] = 255
    ev[:, 0] = 255; ev[CHEST[1], CHEST[0]] = 100; x, z = NAVE.start; ev[z * 3 + 2, x * 3:x * 3 + 3] = 1; x, z = NAVE.door
    if state == 3: ev[z * 3 + 2, x * 3 + 1] = 2
    return ev


AT = ((0, 2 * H), (W, 0), (0, H), (W, H))                                # where on the map each picture is kept; what is seen stands at (0, 0)


def write():
    from tla_import import MAPS, ROOT
    from tla_pieces import Canvas, pack
    lows = [compose(i) for i in range(4)]; D.W, D.H = 2 * W, 3 * H; dark = np.zeros_like(lows[0]); dark[..., 3] = 255; dark[..., :3] = (8, 8, 16); whole = np.concatenate([np.concatenate(q, 1) for q in (lows[:2], lows[2:], (lows[0], dark))], 0); whole = D.fewer(whole, 985, ())
    grid = D.tiles(whole, np.zeros_like(whole), 13)[0]; c = Canvas(2 * W, 3 * H); evs = [events(i) for i in range(4)]; c.event = np.concatenate([np.concatenate(q, 1) for q in (evs[:2], evs[2:], (evs[0], np.full((H, W), 255)))], 0); c.tiles = (grid, np.full_like(grid, None))
    print(pack(c, 'fab_cathedral', 'Field_FabCathedral', 'Our own nave, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/cathedral.py', (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), seen=(W, H)))
    q = MAPS / 'fab_cathedral/map.s'; q.write_text(q.read_text().replace('\ttreasure_spots_end', f'\ttreasure_spot {CHEST[0]}, {CHEST[1]}, 100\n\ttreasure_spots_end', 1))
    n = NAVE; out = '/* Written by tools/ashfall_devkit/map_factory/cathedral.py from cathedral_plan.py: the nave by cells of three squares. */\n#define NAVE_W %d\n#define NAVE_H %d\n#define NAVE_MIRRORS %d\n#define NAVE_BEAM_Z %d\n' % (CW, CH, len(n.mirrors), P.BEAM[1])
    out += '/* wall, grille, floor, ice, lamp, mirror, the great door */\nenum { CELL_WALL, CELL_GRILLE, CELL_FLOOR, CELL_ICE, CELL_LAMP, CELL_MIRROR, CELL_DOOR };\nstatic const u8 sNave[NAVE_H][NAVE_W] = {\n' + ''.join('    {' + ', '.join(str({'#': 0, '=': 1, '.': 2, 'S': 2, '*': 3, 'L': 4, '/': 5, chr(92): 5, 'X': 6}[n.g[x, z]]) for x in range(CW)) + '},\n' for z in range(CH)) + '};\n'
    out += '/* the mirrors\' cells, and which way each stands at first: 1 is the back slash */\nstatic const u8 sMirrors[NAVE_MIRRORS][3] = {' + ', '.join('{%d, %d, %d}' % (*m, n.g[m] == chr(92)) for m in n.mirrors) + '};\n'
    out += '/* where on the map each picture of the nave is kept */\nstatic const u8 sPictures[4][2] = {' + ', '.join('{%d, %d}' % q for q in AT) + '};\nstatic const u8 sIce[%d][2] = {' % len(n.ice) + ', '.join('{%d, %d}' % q for q in n.ice) + '};\nstatic const u8 sLamps[3][2] = {' + ', '.join('{%d, %d}' % q for q in sorted(n.lamps)) + '};\n'
    (ROOT / 'games/tbs/src/scene/nave_plan.inc').write_text(out)


if __name__ == '__main__':
    STAND.update(furniture()); PIECES.update(pieces())
    D.W, D.H = W, H; p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--write', action='store_true'); a = p.parse_args()
    if a.write: write(); raise SystemExit
    o = Image.new('RGB', (W * 32 + 16, H * 32 + 16))
    for i in range(4): o.paste(Image.fromarray(compose(i)[..., :3]), (i % 2 * (W * 16 + 16), i // 2 * (H * 16 + 16)))
    o.save(a.png)
