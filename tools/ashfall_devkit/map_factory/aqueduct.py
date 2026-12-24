#!/usr/bin/env python3
"""The Sunken Aqueduct, the old waterworks above Altin: a cave under two falls, with stone channels cut across its floor, and the cistern behind it.

The plan is ours. The rock is the Lost Age's green caves (maps 12 to 18), chosen square by square as in salt_vein.py; the falls and the water are map 17's, the
cut stone round the channels is map 194's. Two wheels send the water: WAYS says which channel runs, and the scene lays the wet or the dry squares of each.
"""
import argparse, ctypes, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from tla_import import MAPS, ROOT
from tla_rooms import Room
import bleakwatch_rooms as R
import salt_vein as V
from salt_vein import VOID, WALL, FLOOR

ART, NAME, W, H = 'fab_aqueduct', 'Field_FabAqueduct', 46, 42
WATER = 3
FALLS = (14, 29)                    # the left square of each, three wide
FALL_FOOT, FALL_DOWN = 12, 4        # the last row of the piece the falls come in, and how much further down it stands here
# The channels (x, z, w, h). P and Q always run and meet the rest at X and Y; the first wheel sends P's water to U, V or R, the second Q's to V, W or S; O is the
# way to Altin, dry until the cistern is let out. A row of drains (DRAINS) closes the end of each.
CHANNELS = {'p': [(14, 17, 3, 5)], 'q': [(29, 17, 3, 2)], 'x': [(14, 22, 3, 3)], 'y': [(29, 19, 3, 3)],
            'u': [(4, 22, 10, 3)], 'v': [(17, 22, 7, 3), (21, 19, 8, 3)], 'w': [(32, 19, 10, 3)],
            'r': [(14, 25, 3, 3), (11, 28, 6, 3), (11, 31, 3, 3)], 's': [(29, 22, 3, 6), (29, 28, 5, 3), (31, 31, 3, 4)], 'o': [(20, 32, 3, 10)]}
DRAINS = ((3, 22, 1, 3), (42, 19, 1, 3), (11, 34, 3, 1), (31, 35, 3, 1), (20, 31, 3, 1))
GROUNDS = {'NW': (8, 19), 'N': (20, 18), 'NE': (38, 17), 'SW': (7, 28), 'S': (24, 37), 'SE': (38, 27)}
EDGES = {'u': ('NW', 'SW'), 'v': ('N', 'S'), 'w': ('NE', 'SE'), 'r': ('SW', 'S'), 's': ('S', 'SE')}
DOOR = 37                           # the stone doorway to the cistern: its left square; three by three


def plan():
    m = np.zeros((H, W), bool)
    def block(x0, z0, x1, z1): m[z0:z1, x0:x1] = 1
    V.H, V.W = H, W
    block(6, 14, 40, 26); block(3, 18, 43, 25)
    V.disc(m, 7, 20, 4.6, 5); V.disc(m, 39, 18, 4.6, 4.2)
    m[14:15, 20:24] = 0; m[14:16, 5:8] = 0
    V.disc(m, 7, 28, 4.6, 6.4); V.disc(m, 38, 28, 5.2, 6.6); V.disc(m, 23, 30, 8, 5); block(9, 24, 40, 32); block(9, 28, 16, 35); block(27, 24, 36, 36); block(17, 28, 29, 34)
    block(19, 34, 28, 42)                                                                     # the way in, with the dry channel beside it
    m[35:, :19] = 0; m[36:, 28:] = 0
    m[:14] = 0; m[:, :3] = m[:, -3:] = 0
    from scipy.ndimage import binary_opening
    n = binary_opening(np.pad(m, ((0, 3), (0, 0)), mode='edge'), np.ones((3, 3)))[:H]
    for _ in range(2):                                                                        # no square corner where a floor narrows toward us
        for z in range(2, H - 3):
            for x in range(2, W - 2):
                for d in (-1, 1):
                    if not n[z, x] and n[z - 1, x] and n[z, x - d] and n[z + 1, x - d] and n[z - 1, x + d] and not n[z + 1:z + 3, x].any() and not n[z, x + d]: n[z, x] = 1
    return n


def wanted(m):
    t = V_wanted(m)
    from scipy.ndimage import binary_dilation
    t[binary_dilation(m, np.ones((3, 3))) & (t == VOID)] = WALL                               # one square of rock round every floor
    for x in range(W):                                                                        # the way in runs off the map
        if m[H - 1, x]: t[H - 1, x] = FLOOR
    return t


V_wanted = V.wanted


# The twelve colours the caves' floor is drawn in. Nothing else is ground: the rock has highlights as green as the grass.
GROUND = [(160, 216, 136), (152, 208, 168), (144, 200, 128), (192, 224, 128), (120, 192, 176), (168, 224, 184), (80, 184, 136), (192, 216, 160), (168, 208, 152), (104, 168, 104), (200, 232, 200), (136, 208, 160)]


def ground(im):
    v = im[..., 0].astype(int) * 65536 + im[..., 1].astype(int) * 256 + im[..., 2].astype(int); return np.isin(v, [a * 65536 + b * 256 + c for a, b, c in GROUND])


def sources():
    if not sources.kept:
        for n in range(12, 19):
            for flip in (0, 1):
                p = Room(n, 0, 0, 64, 64, None, sun=())
                if flip: p.flip()
                im = V.picture(p).reshape(64, 16, 64, 16, 3).transpose(0, 2, 1, 3, 4); r, g, b = im[..., 0], im[..., 1], im[..., 2]
                moss = ground(im).mean((2, 3)); lit = (im.sum(-1) > 110).mean((2, 3)); water = ((b > g + 18) & (b > r + 40) & (b > 150)).mean((2, 3)); red = ((r > g + 40) & (r > b + 40)).mean((2, 3))
                lab = np.where(lit < .25, VOID, np.where(moss > .62, FLOOR, WALL)); lab = np.where(water > .4, WATER, lab); lab[im.sum((-1, -2, -3)) == 0] = VOID
                sources.kept.append((p, im, lab, 1 - moss - (1 - lit), moss, lit, np.maximum(red, np.where(water > .03, 1, 0)), np.asarray(p.event)))
    return sources.kept


sources.kept = []


def doors(si):
    """squares near a way out of theirs: stairs, holes and openings"""
    from tla_import import Place
    ev = np.asarray(Place(12 + si // 2, 0, 0, 64, 64).event); ev = ev[:, ::-1] if si % 2 else ev; way = (ev > 0) & (ev < 240); out = way.copy()
    for d in ((-1, 0), (1, 0), (0, 1), (0, -1), (-2, 0)): out |= np.roll(way, d, (0, 1))
    im = sources.kept[si][1]; pit = ((im.sum(-1) < 40).mean((2, 3)) > .1) & (sources.kept[si][5] > .5); lab = np.pad(sources.kept[si][2], 1)
    return out | pit & np.array([[not (lab[z:z + 3, x:x + 3] == VOID).any() for x in range(64)] for z in range(64)])


def fixed():
    """the falls as map 17 has them: {our square: (source, its square)}"""
    out = {}
    for f in FALLS:
        for z in range(-FALL_DOWN, FALL_FOOT + 1):
            for x in (range(14, 22) if z < 10 else range(15, 20)): out[z + FALL_DOWN, f + x - 16] = (10, max(z, 0), x)       # sources()[10] is map 17 as it is
    return out


def lay(m, seed=1, sweeps=400):
    """salt_vein.lay, with some squares given"""
    S, given = sources(), fixed(); goal = wanted(m); spots, hood, tiles, feats = [], [], [], []
    near = [(z, x) for z in range(-3, 4) for x in range(-3, 4)]; wt = np.array([{0: 260, 1: 60, 2: 9, 3: 2}[max(abs(z), abs(x))] for z, x in near], np.float32); must = {}
    for si, (p, im, lab, rock, moss, lit, other, ev) in enumerate(S):
        L = np.pad(lab, 3); way = doors(si)
        for z in range(0, 63):
            for x in range(1, 63):
                here = (si, z, x) in given.values()
                if not here and (other[z, x] > .02 or z < 1 or way[z, x]): continue
                if not here and lab[z, x] == FLOOR and moss[z, x] < .90 and (np.pad(lab, 1)[z:z + 3, x:x + 3] == FLOOR).all(): continue
                if here: must[si, z, x] = len(spots)
                spots.append((si, z, x)); hood.append(L[z:z + 7, x:x + 7].ravel()); tiles.append(im[z, x]); feats.append((moss[z, x], lit[z, x], here))
    T = np.array(tiles, np.float32); hood = np.array(hood); F = np.array(feats); key, keep = {}, []
    for i, (t, h) in enumerate(zip(T, hood)):
        k = (t.tobytes(), h.tobytes(), i if F[i, 2] else -1)
        if k not in key: key[k] = i; keep.append(i)
    back = {k: i for i, k in enumerate(keep)}; must = {q: back[i] for q, i in must.items()}
    spots = [spots[i] for i in keep]; hood, T, F = hood[keep], T[keep], F[keep]; K = len(spots); print('squares to choose from', K, flush=True)
    G = np.pad(goal, 3); G[-3:] = G[-4]; want = np.array([[G[z:z + 7, x:x + 7].ravel() for x in range(W)] for z in range(H)]).reshape(H * W, 49); cost = np.zeros((H * W, K), np.float32)
    for j in range(49): cost += wt[j] * (want[:, j, None] != hood[None, :, j])
    r9 = want.reshape(-1, 7, 7)[:, 2:5, 2:5].reshape(-1, 9)
    cost += 900 * ((r9 == FLOOR).all(1)[:, None] & (F[None, :, 0] < .995)); cost += 900 * ((r9 == VOID).all(1)[:, None] & (F[None, :, 1] > 0)); cost[:, F[:, 2] > 0] += 1e5
    for (z, x), q in given.items(): cost[z * W + x] = 1e6; cost[z * W + x, must[q]] = 0
    look = {si: np.pad(s[1], ((1, 1), (1, 1), (0, 0), (0, 0), (0, 0))) for si, s in enumerate(S)}
    def beside(dz, dx):
        a = np.array([look[si][z + 1 + dz, x + 1 + dx] for si, z, x in spots], np.float32).reshape(K, -1); b = T.reshape(K, -1); c = np.array([look[si][z + 1 - dz, x + 1 - dx] for si, z, x in spots], np.float32).reshape(K, -1)
        d1 = ((a ** 2).sum(1)[:, None] + (b ** 2).sum(1)[None] - 2 * a @ b.T) / a.shape[1]; d2 = ((b ** 2).sum(1)[:, None] + (c ** 2).sum(1)[None] - 2 * b @ c.T) / a.shape[1]
        return (200 * np.minimum(1, np.sqrt(np.maximum(np.minimum(d1, d2), 0)) / 42)).astype(np.float32)
    fr, fd = beside(0, 1), beside(1, 0); so = Path('/tmp/salt_vein.so'); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', str(so), str(Path(__file__).with_name('salt_vein.c')), '-lm'], check=True)
    f = ctypes.CDLL(str(so)).solve; f.restype = ctypes.c_double; ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p); best = None
    cost, fr, fd = (np.ascontiguousarray(a) for a in (cost, fr, fd)); pick = np.zeros(H * W, np.int32)
    print('fit', round(f(H, W, K, ptr(cost), ptr(fr), ptr(fd), ptr(pick), sweeps, ctypes.c_double(60), ctypes.c_ulonglong(seed))), flush=True)
    return np.array(spots)[pick.reshape(H, W)]


def cave(m):
    keep, key = Path('/tmp/aqueduct_pick.npz'), np.append(wanted(m).ravel(), FALLS)
    old = np.load(keep) if keep.exists() else None
    if old is not None and old['goal'].shape == key.shape and (old['goal'] == key).all(): at = old['at']
    else: at = lay(m); np.savez(keep, goal=key, at=at)
    S = sources(); out = Room(17, 0, 0, W, H, None, sun=()); at = at.copy(); at[12, 40:42] = at[1, 1]                                 # a rim over nothing
    look = np.array([[S[at[z, x][0]][4][at[z, x][1], at[z, x][2]] for x in range(W)] for z in range(H)]); inner = lambda z, x, d: m[z - d:z + d + 1, x - d:x + d + 1].all()
    for z in range(15, H):                                                                    # a loose stone stays where there is room to walk round it, and crumbs go
        for x in range(3, W - 3):
            if look[z, x] < .995 and m[max(0, z - 1):z + 2, x - 1:x + 2].all() and (look[z - 1, x - 1:x + 2].min() > .6):
                if look[z, x] < .6 and 17 < z < 31 and not 11 < x < 35 and inner(z, x, 2) and all(abs(x - a) + abs(z - b) > 3 for a, b in WHEELS) and not any(c[0] - 3 < x < c[0] + c[2] + 2 and c[1] - 3 < z < c[1] + c[3] + 2 for q in CHANNELS.values() for c in q): continue
                at[z, x] = PLAIN[z % 2][x % 2]; look[z, x] = 1
    for x, z in ((16, 33), (41, 33)):                                               # crumbs by the rim
        m[z, x] = 1; at[z, x] = PLAIN[z % 2][x % 2]
    for z, x in np.ndindex(H, W):
        si, a, b = at[z, x]; p = S[si][0]
        for l in range(3): out.art[l][z, x] = out.metatile(p.metatiles[int(p.art[l][a, b])])
    for l in (1, 2):                                                                          # nor is it a plain square in a row of colours we are about to use
        for z, x in np.ndindex(H, W):
            q = out.metatiles[int(out.art[l][z, x])]
            if any(e & 1023 == 512 and e for e in q):
                assert all(e & 1023 in (0, 512, 544) for e in q) or any(e & 1023 == 512 for e in q)
                out.art[l][z, x] = out.metatile(tuple(25120 if e & 1023 == 512 else e for e in q))
    far, given = np.pad(wanted(m), 1, mode='edge'), fixed()
    for z, x in np.ndindex(H, W):
        if (z, x) not in given and ((far[z:z + 3, x:x + 3] == VOID).all() or (x, z) == (7, 11)): out.art[0][z, x] = out.art[1][z, x] = out.art[2][z, x] = out.metatile((25120,) * 4)
    black = out.metatile((25153,) * 4)                                                        # a square of nothing is black, not see-through
    for z, x in np.ndindex(H, W):
        if all(not out.metatiles[int(out.art[0][z, x])][q] & 1023 or out.metatiles[int(out.art[0][z, x])][q] & 1023 in (0, 512, 544) for q in range(4)): out.art[0][z, x] = black
    return out, at, S


def strips():
    """the cut stone along the water, as map 194 has it: by the side of the ground it edges"""
    q = lambda x, z: V.shot(194, x, z, 1, 1)
    out = {}
    for side, (x, z) in dict(w=(29, 47), e=(33, 47), s=(30, 49), n=(30, 54)).items():
        im = q(x, z); keep = np.zeros((16, 16), bool); keep[dict(w=np.s_[:, :7], e=np.s_[:, -7:], s=np.s_[-6:], n=np.s_[:6])[side]] = 1; im[~keep] = 0; out[side] = im
    return out


def bed(m):
    """the bottom of a channel with the water gone: 194's paving, wet and dark"""
    im = V.shot(194, 29, 55, 3, 3)[:48, :48].astype(int); lum = im[..., :3].mean(-1, keepdims=True); im[..., :3] = np.clip((im[..., :3] * .35 + lum * .65) * (.50, .56, .54), 0, 255); return im.astype(np.uint8)


def furnish(p, m):
    from weighhouse import Bench
    edge, floor = strips(), bed(m); p.spare, p.closed = {}, set()
    wet = np.zeros((H, W), bool); drains = np.zeros((H, W), bool); owner = {}
    for k, rects in CHANNELS.items():
        for x, z, w, h in rects:
            wet[z:z + h, x:x + w] = 1
            for j, i in np.ndindex(h, w): owner[z + j, x + i] = k
    for x, z, w, h in DRAINS: drains[z:z + h, x:x + w] = 1
    src = Room(17, 0, 0, 64, 64, None, sun=())
    grate = V.shot(194, 30, 47, 1, 1); door = V.hue(V.shot(194, 30, 42, 3, 3), lambda h, l, s_: (.55, l, .30) if h < .2 or h > .8 else (h, l, s_))
    for z, x in np.argwhere(wet | drains):
        p.art[0][z, x] = p.metatile(src.metatiles[int(src.art[0][RIPPLE[1] + z % 2, RIPPLE[0] + x % 2])]); p.art[1][z, x] = p.art[2][z, x] = p.blank; p.event[z, x] = 255
    b = Bench(p)
    b.palette('stone', [*edge.values(), *edge.values(), floor, grate, grate]); b.palette('door', [door])
    for z, x in np.argwhere(drains): b.put('stone', grate, x * 16, z * 16)
    full = wet | drains
    for f in FALLS: full[FALL_DOWN + 10:FALL_DOWN + FALL_FOOT + 1, f - 1:f + 4] = 1            # and round the pool under each fall
    for z, x in np.argwhere(~full & m & (p.event == 0)):                                                      # the ground's own edge is cut stone wherever it meets a channel
        im = np.zeros((16, 16, 4), np.uint8)
        for side, dx, dz in (('w', -1, 0), ('e', 1, 0), ('s', 0, 1), ('n', 0, -1)):
            if 0 <= z + dz < H and full[z + dz, x + dx]: V.over_(im, edge[side])
        if im[..., 3].any(): b.put('stone', im, x * 16, z * 16)
    for k in 'uvwrso':
        saved = p.art[2].copy()
        for z, x in (q for q in owner if owner[q] == k):
            c = floor[z % 3 * 16:z % 3 * 16 + 16, x % 3 * 16:x % 3 * 16 + 16].copy(); near = lambda dx, dz: owner.get((z + dz, x + dx), '#' if (z + dz < H and drains[z + dz, x + dx]) else None)
            if near(0, -1) is None: c[:4, :, :3] //= 2                                       # the shade of the side
            if near(-1, 0) is None: c[:, :3, :3] //= 2
            for side, dx, dz in (('w', -1, 0), ('e', 1, 0), ('n', 0, -1), ('s', 0, 1)):      # the board let down where it leaves water that runs
                if near(dx, dz) in ('x', 'y'): V.over_(c, edge[side])
            b.put('stone', c, x * 16, z * 16); p.spare[x, z] = int(p.art[2][z, x])
        p.art[2] = saved
    still(p)
    dx = DOOR; dz = next(z for z in range(12, 20) if (p.event[z, dx:dx + 3] == 0).all()) - 3; print('door', dx, dz)        # it stands on the ground
    p.door = dx + 1, dz + 3
    for z, x in np.ndindex(3, 3):
        for l in range(3): p.art[l][dz + z, dx + x] = p.blank
    b.put('door', door, dx * 16, dz * 16); p.event[dz:dz + 3, dx:dx + 3] = 255; p.event[dz + 2, dx + 1] = 2
    p.event[H - 1, 23:28] = np.where(m[H - 1, 23:28], 1, 255)
    p.files = [p.files[0], *(b.S[k * 512:k * 512 + 512] for k in range(3)), p.files[4]]; p.colours = np.asarray(p.colours).astype(int) & 248; p.colours[0, 0] = 0
    print('palette rows', sorted(b.taken), 'tiles of ours', len(b.made))


def still(p):
    """Ten by ten squares of nothing in the corner: laid over a channel they uncover its water again and shut it."""
    p.ground_twice = True; assert (p.event[:10, :10] == 255).all()
    for l in range(3): p.art[l][:10, :10] = p.blank


PLAIN = [[(4, 6, 19), (4, 6, 20)], [(4, 7, 19), (4, 7, 20)]]        # map 14's bare floor
WHEELS = ((38, 27), (8, 19), (22, 17))
RIPPLE = (15, 44)


def seen(p):
    """What the picture shows and what stops you must agree."""
    import tempfile
    f = tempfile.mktemp('.png'); R.picture(p, f, 1); im = np.array(Image.open(f).convert('RGB')).reshape(H, 16, W, 16, 3).transpose(0, 2, 1, 3, 4)
    stone = np.unique(np.concatenate([v[v[..., 3] > 0][:, :3] for v in strips().values()]) & 248, axis=0); like = lambda q: np.minimum(1, ground(q).mean() + (np.abs(q.reshape(-1, 1, 3).astype(int) - stone[None].astype(int)).sum(-1).min(1) < 40).mean())
    wrong = [(x, z, round(float(like(im[z, x])), 2)) for z, x in np.ndindex(H, W) if p.event[z, x] == 0 and like(im[z, x]) < .75] + [(x, z, 'shut') for z, x in np.ndindex(H, W) if 14 < z and p.event[z, x] == 255 and ground(im[z, x]).mean() > .9]
    wrong += [(x, z, 'pale') for z, x in np.ndindex(H, W) if im[z, x].std((0, 1)).max() < 2 and im[z, x].sum(-1).max() > 60]
    assert not wrong, wrong


def check(p):
    """Walk it square by square with the water in every place the wheels can put it: the six grounds join only over dry channels, and every bit of floor is reached."""
    from scipy.ndimage import label
    for g1 in 'uvr':
        for g2 in 'vws':
            ev = p.event.copy()
            for k in EDGES:
                if k not in (g1, g2):
                    for x, z, w, h in CHANNELS[k]: ev[z:z + h, x:x + w] = 0
            x, z, w, h = CHANNELS['o'][0]; ev[z:z + h, x:x + w] = 0
            n, c = label(ev < 60); at = {k: n[z, x] for k, (x, z) in GROUNDS.items()}; assert all(at.values()), at
            join = {k: k for k in GROUNDS}
            def root(k):
                while join[k] != k: k = join[k]
                return k
            for k, (a, b) in EDGES.items():
                if k not in (g1, g2): join[root(a)] = root(b)
            for a in GROUNDS:
                for b in GROUNDS: assert (at[a] == at[b]) == (root(a) == root(b)), (g1, g2, a, b)
            lost = [(int(x), int(z)) for z, x in np.argwhere((n > 0) & ~np.isin(n, list(at.values())))]
            assert not lost, (g1, g2, lost)


def build():
    m = plan(); p, at, S = cave(m)
    keep = {(z, x) for z, x in fixed()}; solid = np.array([[S[at[z, x][0]][4][at[z, x][1], at[z, x][2]] < .75 for x in range(W)] for z in range(H)])
    none = ((0, 0, 0, 0), p.metatiles[p.blank])
    for z, x in np.ndindex(H, W):                                                            # near edges: down from the layer over people, which is for falling water
        if (z, x) in keep or p.metatiles[int(p.art[1][z, x])] in none: continue
        if p.metatiles[int(p.art[2][z, x])] in none: p.art[2][z, x] = p.metatile(tuple(e + (p.header[8] - p.header[9]) * 512 if e else 0 for e in p.metatiles[int(p.art[1][z, x])]))
        p.art[1][z, x] = p.blank
    p.event = np.where(m & ~solid, 0, 255); p.shape = np.full((H, W), p.level(0))
    for z, x in keep: p.event[z, x] = 255
    p.header[5:7] = 1, 2; furnish(p, m); p.shape[(p.event >= 40) & (p.event < 60)] = p.level(16); check(p); seen(p); return p, m


# The cistern: map 194's stone, square by square. The lake (LAKE) is let out at the wheel and its bed is the way to the door.
CW, CH, LAKE, CDOOR = 17, 22, (2, 7, 13, 6), (8, 4)


def cistern():
    from weighhouse import Bench
    p = Room(194, 22, 41, CW, CH, None, sun=()); src = Room(194, 0, 0, 64, 64, None, sun=())
    for l in range(3): p.art[l][:] = p.blank
    p.event[:] = 255; p.shape[:] = p.level(0)
    def lay(x, z, a, b, flip=False, e=255):
        for l in range(3):
            q = src.metatiles[int(src.art[l][b, a])]
            if flip: q = tuple(v ^ 1024 if v & 1023 else v for v in (q[1], q[0], q[3], q[2]))
            p.art[l][z, x] = p.metatile(q)
        p.event[z, x] = e
    wall = [(42, 0), (43, 0), (44, 0), (43, 0), (44, 0), (45, 0), (46, 0), (47, 0), (48, 0), (49, 0), (50, 0), (51, 0), (50, 0), (43, 1), (42, 1)]
    for i, (a, f) in enumerate(wall):
        for b in range(44, 48): lay(1 + i, b - 43, a, b, f)
    for x in range(2, 15):
        if x not in (7, 8, 9): lay(x, 5, 28 + x % 6, 56, e=0)
        lay(x, 6, 30 if x % 2 else 32, 49, e=0); lay(x, 13, 28 + (x - 2) % 7 if 2 < x < 14 else 30, 54, e=0)
        for z in range(14, 17): lay(x, z, 28 + (x + z) % 5 + 1, 55 + z % 2, e=0)
        for z in range(7, 13): lay(x, z, 24 + x % 4, 50 + z % 2)
        lay(x, 17, 50 + x % 3, 50)
    for x in (7, 8, 9): lay(x, 5, 28 + x % 6, 55, e=0)
    for z in range(5, 17):
        a, b = (23, 50 + z % 2) if 7 <= z < 13 else (27, 55); c = 39 if a == 23 else 35
        lay(1, z, a, b); lay(15, z, c, b)
    lay(1, 17, 42, 50); lay(15, 17, 55, 50)
    for z in range(17, CH): [lay(7 + k, z, 30 + k, 58 if z == 17 else 59, e=0 if k == 1 else 255) for k in range(3)]
    both = 0                                                                                  # nothing here hangs over people: the water comes down a layer
    for z, x in np.ndindex(CH, CW):
        top, low = (p.metatiles[int(p.art[l][z, x])] for l in (1, 2)); up = tuple(e + (p.header[8] - p.header[9]) * 512 if e else 0 for e in top)
        if p.art[1][z, x] == p.blank: continue
        clear = lambda e: e & 1023 == p.metatiles[p.blank][0] & 1023 or not e
        both += any(not clear(a) and not clear(b) for a, b in zip(top, low)); p.art[2][z, x] = p.metatile([a if clear(b) else b for a, b in zip(up, low)]); p.art[1][z, x] = p.blank
    print('two things on one square', both)
    p.event[CH - 1, 8] = 1; p.event[4, 8] = 52; p.event[12, 2:15] = 50
    floor, grate = bed(None), V.shot(194, 30, 47, 1, 1); b = Bench(p); b.palette('stone', [floor, grate, grate])
    for x in (3, 5): b.put('stone', grate, x * 16, 14 * 16)                                    # the outlet the stone lies on, and the hole beside it
    x0, z0, w, h = LAKE; saved = p.art[2].copy(); p.spare = {}
    for z, x in np.ndindex(h, w):
        c = floor[z % 3 * 16:z % 3 * 16 + 16, x % 3 * 16:x % 3 * 16 + 16].copy()
        if not z: c[:6, :, :3] //= 2
        if not x: c[:, :4, :3] //= 2
        b.put('stone', c, (x0 + x) * 16, (z0 + z) * 16); p.spare[x0 + x, z0 + z] = int(p.art[2][z0 + z, x0 + x])
    p.art[2] = saved; p.ground_twice = True; p.header[5:7] = 1, 2
    p.files = [p.files[0], *(b.S[k * 512:k * 512 + 512] for k in range(3)), p.files[4]]; p.colours = np.asarray(p.colours).astype(int) & 248; p.colours[0, 0] = 0; p.shape[(p.event == 50) | (p.event == 52)] = p.level(16)
    from scipy.ndimage import label
    for dry in (0, 1):
        ev = p.event.copy()
        if dry: ev[z0:z0 + h, x0:x0 + w] = 0
        n, k = label((ev < 50) | (ev == 52)); assert k == 2 - dry and (n[CH - 1, 8] == n[4, 8]) == bool(dry), (dry, k)
    return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args(); p, m = build()
    if args.png:
        R.picture(p, args.png, 1); kept = p.art[2].copy()
        for (x, z), v in p.spare.items(): p.art[2][z, x] = v
        R.picture(p, args.png.replace('.png', '_dry.png'), 1); p.art[2] = kept
    q = cistern()
    if args.png:
        name = args.png.replace('.png', '_cistern.png'); R.picture(q, name, 1); kept = q.art[2].copy()
        for (x, z), v in q.spare.items(): q.art[2][z, x] = v
        R.picture(q, name.replace('.png', '_dry.png'), 1); q.art[2] = kept
    if args.write:
        from tla_import import TLA
        import shutil
        for room, art, name, n in ((p, ART, NAME, 17), (q, 'fab_cistern', 'Field_FabCistern', 194)):
            print(room.write(art, name, 'Our own plan in the Lost Age\'s rock and stone: tools/ashfall_devkit/map_factory/aqueduct.py', own_art=True, blend='games/tbs/src/map/fab_aqueduct/blend.script.lz', anims=f'games/tbs/src/map/{art}/tileset_anims.script.lz'))
            shutil.copy(TLA / f'map/map_{n:03d}/animation.tsv', MAPS / art / 'tileset_anims.tsv')
