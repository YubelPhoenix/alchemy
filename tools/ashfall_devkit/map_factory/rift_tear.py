#!/usr/bin/env python3
"""The Rift's Crossbone room and its Hall of Fractured Worlds: where floors of different worlds meet they are torn, as in the Nexus (nexus_tear.py, 25 December 2026).

Only pictures change: walls, heights, what can be looked at and the squares the scenes copy stay where they are. The hall's two trails of memory (sValeCourtFloor,
sKalayCourtFloor) once copied plain squares of floor; they have torn pieces of their own now, waiting beside the map.
    rift_tear.py [--png DIR] [--write]        always starts from the untorn maps in BASE"""
import argparse, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics')); import viewer
BASE = '5b0d2c7d'; TEMPLE = 'temple'; CRACK = [(24, 16, 24), (72, 32, 104), (144, 88, 176)]      # the dark and its two violets
git = lambda p, text=True: subprocess.run(['git', 'show', f'{BASE}:{p}'], cwd=ROOT, capture_output=True, text=text, check=True).stdout
# kinds of floor: tile numbers, the row they are drawn in, a clean block to take the pattern from (x, z, squares a side). rows: which row holds which kinds, and the places in it that nobody uses.
# colours: how many each kind may keep there; None where its own row is the one it is drawn in
ROOMS = {
    'crossbone': dict(folder='map_191', name='Field_Map191', size=(38, 34), first=512, sheet=('tiles_b.png', 0), states=[()],
                      kinds={'street': ({*range(86, 98), *range(108, 120)}, 8, (9, 11, 2)), 'pier': ({*range(78, 86), *range(98, 108)}, 7, (28, 9, 2)), TEMPLE: ({67, 68, 69}, 8, (4, 5, 1))},
                      rows=[(13, ('pier', TEMPLE), list(range(1, 16))), (9, ('street', TEMPLE), list(range(5, 16)))]),
    'fractured': dict(folder='fab_rift_fractured', name='Field_FabRiftFractured', size=(44, 42), first=586, sheet=('tiles_b.png', 74),
                      states=[(), ('sFracturedWestBridge', 'sFracturedEastBridge', 'sFracturedAncientJoin', 'sFracturedWestReturn'), ('Vale',), ('Kalay',)],
                      kinds={'wood': ({*range(111, 122), *range(143, 155)}, 2, (10, 34, 4)), 'blue': (set(range(385, 409)), 11, (32, 24, 2)), 'ancient': (set(range(573, 586)), 12, (32, 36, 2)), TEMPLE: ({16, 17, 18}, 8, (22, 9, 1))},
                      rows=[(13, ('wood', 'blue', TEMPLE), list(range(1, 16))), (12, ('ancient', TEMPLE), list(range(7, 16)))])}
# the trails: which squares become wood or blue stone, and where their pictures wait (x, z of the square that would be 0,0)
TRAILS = {'Vale': ('wood', [(x, 36) for x in range(15, 20)] + [(x, 37) for x in range(15, 33)] + [(15, 38), (21, 38), (22, 38), (23, 38), (29, 38), (30, 38), (31, 36), (32, 36)], (88 - 15, 16 - 36)),
          'Kalay': ('blue', [(35, 32), (36, 32), (34, 33), (35, 33), (34, 34), (35, 34), (36, 34), (34, 35), (35, 35), (33, 36), (34, 36), (33, 37)], (88 - 33, 20 - 32))}


class Room:
    def __init__(s, key):
        s.__dict__.update(ROOMS[key]); s.key = key; P = viewer.Project(str(ROOT)); s.path = f'games/tbs/src/map/{s.folder}/'; s.W, s.H = s.size
        import io
        d = s.d = P.load([i for i, r in enumerate(P.rows) if s.name in r][0]); s.pal = np.array(Image.open(io.BytesIO(git(s.path + 'palette.png', False))).getpalette()[:672]).reshape(14, 16, 3)
        s.mt = [tuple(int(v, 16) for v in l.split('\t')) for l in git(s.path + 'metatiles.tsv').splitlines()[1:]]; t = git(s.path + 'map.txt').split('\n'); s.head = t[0]; s.tail = t[-1]
        s.g = [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in (t[1:] if t[-1] else t[1:-1])]; s.new, s.whose, s.ix, s.order = [], [], {}, list(s.kinds)

    def rgb(s, e): return s.pal[e >> 12][np.array(viewer.tile_pixels(s.d['art'], s.d['header'][7] * 512 + (e & 1023), e)).reshape(8, 8)]
    def kind(s, T): out = np.zeros(T.shape, int); [out.__setitem__(np.isin(T & 1023, [*ids]) & (T >> 12 == row), i + 1) for i, (ids, row, _) in enumerate(s.kinds.values())]; return out

    def state(s, laid):
        home = {(x, z): (x, z) for z in range(s.H) for x in range(s.W)}; src = ''.join((ROOT / 'games/tbs/src/scene' / f).read_text() for f in ('rift_fractured_strips.inc',)); turned = {}
        for n in laid:
            if n in TRAILS:
                k, squares, (ox, oz) = TRAILS[n]; home.update({q: (q[0] + ox, q[1] + oz) for q in squares}); turned.update({q: k for q in squares}); continue
            for x, z, w, dx, dz in [tuple(map(int, q)) for q in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}', re.search(n + r'\[\] = \{(.*?)\};', src, re.S)[1])]:
                if dx + w <= s.W and dz < s.H: home.update({(dx + i, dz): (x + i, z) for i in range(w)})
        T = np.zeros((s.H * 2, s.W * 2), int)
        for (x, z), (a, b) in home.items():
            if (x, z) in turned: x0, z0, n = s.kinds[turned[x, z]][2]; a, b = x0 + (x - x0) % n, z0 + (z - z0) % n
            T[z * 2:z * 2 + 2, x * 2:x * 2 + 2] = np.array(s.mt[s.g[b][a][0] & 4095]).reshape(2, 2)
        return T, home

    def tear(s, laid=()):
        T, home = s.state(laid); kind = s.kind(T); K = np.kron(kind, np.ones((8, 8), int)); Y, X = K.shape; rng = np.random.default_rng(4); N = len(s.order); own_t = s.order.index(TEMPLE) + 1
        noise = lambda q: np.tile((lambda a: a / a.std())(gaussian_filter(rng.standard_normal((64, 64)), q, mode='wrap')), (Y // 64 + 1, X // 64 + 1))[:Y, :X]; slow, quick = noise(7), noise(2.2)
        near = distance_transform_edt(K == 0, return_distances=False, return_indices=True); F = K[near[0], near[1]]      # what lies in a wall's place counts as the floor beside it: nothing is torn along a wall
        trail = s.order.index(TRAILS[laid[0]][0]) + 1 if laid and laid[0] in TRAILS else 0      # a trail is torn inside its own squares: only they are laid
        M = np.argmax([gaussian_filter((F == k).astype(float), 6.) + (.15 * slow + .05 * quick) * (k != own_t) - .20 * (k == trail) for k in range(1, N + 1)], 0) + 1; M[K == 0] = 0
        if 'Kalay' in laid:      # its squares end in stairs: the tear stays well inside them. Vale's trail is one square wide and has no room for it
            off, at = distance_transform_edt((K == trail) | (K == 0), return_indices=True); edge = (K == trail) & (off < 3.6 + .8 * np.clip(slow + quick, -1, 1.5)); M[edge] = K[at[0], at[1]][edge]
        gap = np.full((Y, X), 99.)
        for k in range(1, N + 1): gap = np.where(M == k, distance_transform_edt((M == k) | (M == 0)), gap)
        wide = 1.7 + .9 * np.clip(quick + .4 * slow, -1, 2); crack = (M > 0) & (gap <= wide); rim = (M > 0) & (M != own_t) & ~crack & (gap <= wide + 1.1); deep = crack & (gap > wide - 1); im = np.zeros((Y, X, 3), int); T0 = s.state(())[0]
        for i, (_, _, (x0, z0, n)) in enumerate(s.kinds.values()):
            q = np.vstack([np.hstack([s.rgb(int(e)) for e in r]) for r in T0[z0 * 2:(z0 + n) * 2, x0 * 2:(x0 + n) * 2]]); q = np.roll(q, (z0 * 16 % (n * 16), x0 * 16 % (n * 16)), (0, 1)); im[M == i + 1] = np.tile(q, (Y // len(q) + 1, X // len(q) + 1, 1))[:Y, :X][M == i + 1]
        own = np.vstack([np.hstack([s.rgb(int(e)) if kind[j, i] else np.zeros((8, 8, 3), int) for i, e in enumerate(r)]) for j, r in enumerate(T)]); same = (M == K) & (K > 0); im[same] = own[same]
        im[crack] = CRACK[0]; im[deep] = CRACK[1]; im[rim & (slow > .2)] = CRACK[2]; return T, home, kind, M, im, (crack | rim | (M != K)) & (K > 0)

    def colours(s):
        def few(L, n):
            L = list(L)
            while len(L) > n: i, j = min(((i, j) for i in range(len(L)) for j in range(i)), key=lambda p: sum(abs(int(a) - int(b)) for a, b in zip(L[p[0]], L[p[1]]))); L.pop(i)
            return L
        s.sets = []; T0 = s.state(())[0]; K0 = s.kind(T0)
        for row, kinds, free in s.rows:
            slot = {}; left = list(free)
            for i, c in enumerate(CRACK): slot[left.pop(0)] = c
            for k in sorted(kinds, key=lambda k: k != TEMPLE):
                ids, r, _ = s.kinds[k]; L = sorted({tuple(int(v) for v in c) for e in np.unique(T0[K0 == s.order.index(k) + 1]) for c in s.rgb(int(e)).reshape(-1, 3)})
                if r == row: slot.update({i: tuple(int(v) for v in s.pal[row, i]) for i in range(1, 16) if tuple(int(v) for v in s.pal[row, i]) in L and i not in free}); continue
                L = [c for c in L if c not in slot.values()]; L = few(L, min(4 if k == TEMPLE and len(left) > 9 else 3 if k == TEMPLE else len(left), len(L)))
                for c in L: slot[left.pop(0)] = c
            s.sets.append(slot)

    def tile(s, px, which):
        slot = s.sets[which]; ks = np.array(list(slot)); q = ks[np.abs(px[:, :, None] - np.array(list(slot.values()))[None, None]).sum(-1).argmin(-1)]; row = s.rows[which][0] << 12
        for f, a in ((0, q), (1, q[:, ::-1]), (2, q[::-1]), (3, q[::-1, ::-1])):
            if (which, a.tobytes()) in s.ix: return s.ix[which, a.tobytes()] | f << 10 | row
        if s.new:
            near = (np.array(s.new) != q).sum((1, 2)) + 99 * (np.array(s.whose) != which); k = int(near.argmin())
            if near[k] <= 6: s.ix[which, q.tobytes()] = s.first + k; return s.first + k | row
        s.whose.append(which); s.ix[which, q.tobytes()] = s.first + len(s.new); s.new.append(q.astype(np.uint8)); return s.ix[which, q.tobytes()] | row

    def build(s):
        s.colours(); done = {}
        for laid in s.states:
            T, home, kind, M, im, hit = s.tear(laid); out = T.copy()
            for z, x in np.ndindex(T.shape):
                q = np.s_[z * 8:z * 8 + 8, x * 8:x * 8 + 8]
                if not kind[z, x] or not hit[q].any() or home.get((x // 2, z // 2)) in done: continue      # drawn already: a second picture of it would only use up room
                n = np.bincount(M[q].ravel(), minlength=len(s.order) + 1); which = max(range(len(s.rows)), key=lambda w: sum(n[s.order.index(k) + 1] * (1 if k == TEMPLE else 3) for k in s.rows[w][1])); px = im[q].copy()
                px[~np.isin(M[q], [s.order.index(k) + 1 for k in s.rows[which][1]])] = CRACK[0]; out[z, x] = s.tile(px, which)
            for (x, z), at in home.items():
                if at not in done and kind[z * 2:z * 2 + 2, x * 2:x * 2 + 2].any(): done[at] = (tuple(int(v) for v in out[z * 2:z * 2 + 2, x * 2:x * 2 + 2].ravel()), (x, z))
        s.done = done; print(s.key, 'new tiles', len(s.new), 'of', 1024 - s.first, '; squares', len(done)); return s

    def write(s):
        assert len(s.new) <= 1024 - s.first; mt = list(s.mt); ix = {m: i for i, m in enumerate(mt)}; g = [list(r) for r in s.g]
        for (x, z), (m, at) in s.done.items():
            if m not in ix: ix[m] = len(mt); mt.append(m)
            while len(g[z]) <= x: g[z].append((0, *g[z][-1][1:]))
            v, b, h = g[z][x]
            if (x, z) != at and x >= 2 * s.W and any((x, z) == (q[0] + o[0], q[1] + o[1]) for _, L, o in TRAILS.values() for q in L): v, b, h = s.g[at[1]][at[0]]      # a trail's piece brings the walls and height of the square it is laid on
            g[z][x] = (v & ~4095 | ix[m], b, h)
        d = ROOT / s.path; (d / 'map.txt').write_text(s.head + '\n' + '\n'.join(' '.join('%x:%x:%x' % c for c in r) for r in g) + ('' if s.tail else '\n')); (d / 'metatiles.tsv').write_text(git(s.path + 'metatiles.tsv').splitlines()[0] + '\n' + ''.join('\t'.join('0x%x' % v for v in m) + '\n' for m in mt))
        import io
        f, at = s.sheet; old = Image.open(io.BytesIO(git(s.path + f, False))); a = np.array(old)
        for i, t in enumerate(s.new): i += at; a[i // 32 * 8:i // 32 * 8 + 8, i % 32 * 8:i % 32 * 8 + 8] = t
        im = Image.fromarray(a, 'P'); im.putpalette(old.getpalette()); im.save(d / f); pal = s.pal.copy()
        for (row, _, _), slot in zip(s.rows, s.sets):
            for i, c in slot.items(): pal[row, i] = c
        old = Image.open(io.BytesIO(git(s.path + 'palette.png', False))); old.putpalette([int(v) for v in pal.ravel()] + list(old.getpalette()[672:])); old.save(d / 'palette.png')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    for k in ROOMS:
        s = Room(k)
        if a.png:
            for i, laid in enumerate(s.states): Image.fromarray(s.tear(laid)[4].astype(np.uint8)).resize((s.W * 24, s.H * 24), 0).save(f'{a.png}/tear_{k}{i}.png')
        s.build()
        if a.write: s.write()
