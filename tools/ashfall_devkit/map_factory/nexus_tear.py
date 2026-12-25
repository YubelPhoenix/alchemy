#!/usr/bin/env python3
"""The Convergence Nexus: where a street of one world and a pier of another meet the temple, all three are torn (25 December 2026; they met along the edges of squares).

Only the floor's picture changes. Every square keeps its number, its walls and its height, the pieces that wait beside the map for the lights keep their places
(scene/rift_nexus_strips.inc), and the tiles that shimmer are left alone. New tiles go on a sheet this map does not use, in two palette rows it does not use.
    nexus_tear.py --png DIR | --write        always starts from the untorn map in BASE"""
import argparse, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics')); import viewer
BASE = '0cb2a8b9'; MAP = 'games/tbs/src/map/fab_rift_nexus/'; W, H = 40, 42; N = 'Field_FabRiftNexus'
STREET, PIER, TEMPLE = {*range(86, 96), *range(108, 118)}, {*range(78, 86), *range(98, 102), *range(104, 108)}, {67, 68, 69}
DARK, VIOLET, GLOW = (24, 16, 24), (72, 32, 104), (144, 88, 176)
git = lambda p: subprocess.run(['git', 'show', f'{BASE}:{p}'], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def strips():
    s = (ROOT / 'games/tbs/src/scene/rift_nexus_strips.inc').read_text(); out = {}
    for n in ('WestSignal', 'EastSignal', 'ConvergenceBridge', 'LateralWest', 'LateralEast'):
        out[n] = [tuple(map(int, q)) for q in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}', re.search(r'sNexus' + n + r'\[\] = \{(.*?)\};', s, re.S)[1])]
    return out


class Nexus:
    def __init__(s):
        P = viewer.Project(str(ROOT)); d = s.d = P.load([i for i, r in enumerate(P.rows) if N in r][0]); s.pal = np.array(d['palette']).reshape(-1, 16, 3).astype(int)
        s.mt = [tuple(int(v, 16) for v in l.split('\t')) for l in git(MAP + 'metatiles.tsv').splitlines()[1:]]; t = git(MAP + 'map.txt').split('\n'); s.head = t[0]      # an empty row of the grid counts: the shimmer's pictures lie below twenty of them
        s.g = [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in (t[1:-1] if not t[-1] else t[1:])]; s.new, s.whose, s.ix, s.alike = [], [], {}, 7
        used = {e >> 12 for m in s.mt for e in m}; s.rows = [r for r in range(1, 14) if r not in used][:2]; assert len(s.rows) == 2

    def px(s, e): return np.array(viewer.tile_pixels(s.d['art'], s.d['header'][7] * 512 + (e & 1023), e)).reshape(8, 8)
    def rgb(s, e): return s.pal[e >> 12][s.px(e)]

    def state(s, laid=()):
        """the floor's tiles, 80 by 84 of them, as it lies once these strips are laid; and where each square's picture is kept"""
        home = {(x, z): (x, z) for z in range(H) for x in range(W)}
        for n in laid:
            for x, z, w, dx, dz in s.strips[n]:
                if dx + w <= W and dz < H: home.update({(dx + i, dz): (x + i, z) for i in range(w)})
        T = np.zeros((H * 2, W * 2), int)
        for (x, z), (a, b) in home.items(): T[z * 2:z * 2 + 2, x * 2:x * 2 + 2] = np.array(s.mt[s.g[b][a][0] & 4095]).reshape(2, 2)
        return T, home

    def tear(s, laid=()):
        T, home = s.state(laid); ids = T & 1023; kind = np.where(np.isin(ids, [*STREET]), 1, np.where(np.isin(ids, [*PIER]), 2, np.where(np.isin(ids, [*TEMPLE]), 3, 0)))
        big = lambda a: np.kron(a, np.ones((8, 8), int)); K = big(kind); Y, X = K.shape; rng = np.random.default_rng(4)
        noise = lambda q: np.tile((lambda a: a / a.std())(gaussian_filter(rng.standard_normal((64, 64)), q, mode='wrap')), (Y // 64 + 1, X // 64 + 1))[:Y, :X]; slow, quick = noise(7), noise(2.2)
        # the noise repeats every four squares, as the floors do: so do its tiles. What lies in a wall's place counts as the floor beside it, so nothing is torn along a wall
        near = distance_transform_edt(K == 0, return_distances=False, return_indices=True); F = K[near[0], near[1]]
        field = {k: gaussian_filter((F == k).astype(float), 7.) + (.15 * slow + .05 * quick) * (0 if k == 3 else 1) for k in (1, 2, 3)}; M = np.argmax([field[1], field[2], field[3]], 0) + 1; M[K == 0] = 0
        gap = np.full((Y, X), 99.)
        for k in (1, 2, 3): gap = np.where((M == k), distance_transform_edt((M == k) | (M == 0)), gap)
        wide = 1.7 + .9 * np.clip(quick + .4 * slow, -1, 2); crack = (M > 0) & (gap <= wide); rim = (M > 0) & (M < 3) & ~crack & (gap <= wide + 1.1); deep = crack & (gap > wide - 1)
        tex = {}
        for k, (x0, z0, n) in {1: (9, 17, 4), 2: (28, 17, 4), 3: (4, 18, 1)}.items():
            q = np.vstack([np.hstack([s.rgb(int(e)) for e in r]) for r in s.state()[0][z0 * 2:(z0 + n) * 2, x0 * 2:(x0 + n) * 2]]); tex[k] = np.tile(q, (Y // len(q) + 1, X // len(q) + 1, 1))[:Y, :X]
            q = np.roll(np.roll(tex[k], z0 * 16 % (n * 16), 0), x0 * 16 % (n * 16), 1); tex[k] = q
        own = np.vstack([np.hstack([s.rgb(int(e)) if kind[j, i] else np.zeros((8, 8, 3), int) for i, e in enumerate(r)]) for j, r in enumerate(T)]); im = np.zeros((Y, X, 3), int)
        for k in (1, 2, 3): m = M == k; im[m] = tex[k][m]
        im[M == K] = own[M == K]; im[crack] = DARK; im[deep] = VIOLET; im[rim & (slow > .2)] = GLOW
        return T, home, kind, M, im, (crack | rim | (M != K)) & (K > 0)

    def palettes(s):
        """row A: street and temple; row B: pier and temple; both with the dark and its two violets"""
        temple = sorted({tuple(c) for e in TEMPLE for c in s.rgb(e | 8 << 12).reshape(-1, 3)}); A = sorted({tuple(c) for e in STREET for c in s.rgb(e | 8 << 12).reshape(-1, 3)}); B = sorted({tuple(c) for e in PIER for c in s.rgb(e | 7 << 12).reshape(-1, 3)})
        extra = [DARK, VIOLET, GLOW]; near = lambda c, L: min(L, key=lambda q: sum(abs(a - b) for a, b in zip(q, c)))
        def few(L, n):
            L = list(dict.fromkeys(L))
            while len(L) > n:
                i, j = min(((i, j) for i in range(len(L)) for j in range(i)), key=lambda p: sum(abs(a - b) for a, b in zip(L[p[0]], L[p[1]]))); L.pop(i)
            return L
        t = few(temple, 4); s.sets = [t + extra + few([c for c in A if c not in t], 8), t + extra + few([c for c in B if c not in t], 8)]; print('colours', len(temple), len(A), len(B)); return s.sets

    def tile(s, px, which):
        L = np.array(s.sets[which]); q = np.abs(px[:, :, None] - L[None, None]).sum(-1).argmin(-1) + 1
        for f, a in ((0, q), (1, q[:, ::-1]), (2, q[::-1]), (3, q[::-1, ::-1])):
            if (which, a.tobytes()) in s.ix: return s.ix[which, a.tobytes()] | f << 10 | s.rows[which] << 12
        if s.new:                                                    # one that differs from an older one in a few dots takes its place
            near = (np.array(s.new) != q).sum((1, 2)) + 99 * (np.array(s.whose) != which); k = int(near.argmin())
            if near[k] <= s.alike: s.ix[which, q.tobytes()] = 512 + k; return 512 + k | s.rows[which] << 12
        s.whose.append(which)
        s.ix[which, q.tobytes()] = 512 + len(s.new); s.new.append(q.astype(np.uint8)); return s.ix[which, q.tobytes()] | s.rows[which] << 12

    def build(s):
        s.strips = strips(); s.palettes(); done = {}
        for laid in ((), ('WestSignal', 'EastSignal', 'ConvergenceBridge'), ('WestSignal', 'EastSignal', 'ConvergenceBridge', 'LateralWest', 'LateralEast')):
            T, home, kind, M, im, hit = s.tear(laid); out = T.copy()
            for z, x in np.ndindex(T.shape):
                q = np.s_[z * 8:z * 8 + 8, x * 8:x * 8 + 8]
                if not kind[z, x] or not hit[q].any(): continue
                m = M[q]; pier = (m == 2).sum() > (m == 1).sum(); px = im[q].copy(); px[m == (1 if pier else 2)] = DARK; out[z, x] = s.tile(px, int(pier))
            for (x, z), at in home.items():                          # what lies in the open floor is painted as the first state has it; what waits beside the map, as the floor it will join
                if at in done or not kind[z * 2:z * 2 + 2, x * 2:x * 2 + 2].any(): continue
                done[at] = tuple(int(v) for v in out[z * 2:z * 2 + 2, x * 2:x * 2 + 2].ravel())
        # the shimmer in the south room (scene/rift_refraction.inc): eight pictures of eight squares, now this floor, its cracks lit in three of them
        glow = {}
        def lit(e):
            n = (e & 1023) - 512
            if n < 0 or not np.isin(s.new[n], (5, 6)).any(): return e
            if n not in glow: t = s.new[n].copy(); t[s.new[n] == 5], t[s.new[n] == 6] = 6, 7; glow[n] = len(s.new); s.new.append(t)      # 5, 6, 7: the dark and its two violets, in both rows
            return e & ~1023 | 512 + glow[n]
        for f in range(8):
            for z in range(4):
                for x in range(2): m = done.get((19 + x, 33 + z)) or s.mt[s.g[33 + z][19 + x][0] & 4095]; done[80 + f * 2 + x, 104 + z] = tuple(lit(e) for e in m) if f in (4, 5, 6) else m
        s.done = done; print('new tiles', len(s.new), 'squares', len(done)); return s

    def write(s):
        mt = list(s.mt); ix = {m: i for i, m in enumerate(mt)}; g = [list(r) for r in s.g]
        for (x, z), m in s.done.items():
            if m not in ix: ix[m] = len(mt); mt.append(m)
            v, b, h = g[z][x]; g[z][x] = (v & ~4095 | ix[m], b, h)
        assert len(mt) < 4096 and len(s.new) <= 512; d = ROOT / MAP; (d / 'map.txt').write_text(s.head + '\n' + ''.join(' '.join('%x:%x:%x' % c for c in r) + '\n' for r in g)); (d / 'metatiles.tsv').write_text(git(MAP + 'metatiles.tsv').splitlines()[0] + '\n' + ''.join('\t'.join('0x%x' % v for v in m) + '\n' for m in mt))
        sheet = np.zeros((128, 256), np.uint8)
        for i, t in enumerate(s.new): sheet[i // 32 * 8:i // 32 * 8 + 8, i % 32 * 8:i % 32 * 8 + 8] = t
        old = Image.open(d / 'tiles_a.png'); im = Image.fromarray(sheet, 'P'); im.putpalette(old.getpalette()); im.save(d / 'tiles_b.png'); print('sheet like', old.size, old.mode, im.size)
        pal = s.pal.copy()
        for r, L in zip(s.rows, s.sets): pal[r, 1:1 + len(L)] = L
        im = Image.fromarray(np.arange(224, dtype=np.uint8).reshape(14, 16), 'P'); im.putpalette([int(v) for v in pal[:14].ravel()] + [0] * 96); im.save(d / 'palette.png')
        q = d / 'map.s'; t = q.read_text()
        if N + '_Palette' not in t:
            t += ''.join(f'\n\t.global {N}_{a}\n{N}_{a}:\n\t.incbin "{MAP}{f}"\n\t.balign 4, 0\n' for a, f in (('Palette', 'palette.gbapal.lz'), ('TornTilesB', 'tiles_b.4bpp.mtf'))); q.write_text(t)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); s = Nexus(); s.strips = strips()
    if a.png:
        for n, laid in (('shut', ()), ('joined', ('WestSignal', 'EastSignal', 'ConvergenceBridge', 'LateralWest', 'LateralEast'))): Image.fromarray(s.tear(laid)[4].astype(np.uint8)).resize((W * 32, H * 32), 0).save(f'{a.png}/nexus_{n}.png')
    s.build()
    if a.write: s.write()
