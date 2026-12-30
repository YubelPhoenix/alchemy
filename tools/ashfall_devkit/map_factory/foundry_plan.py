#!/usr/bin/env python3
"""The Mirror-Foundry's plan (docs/namaris-story.md, part six). Isaac carries a lamp. Lit, it comes back off the mirrors and nobody can walk between them ('G'); put out, only the warm pipes
in the floor can be seen, and nobody can walk where there are none ('D'). It is lit and put out at the braziers ('S') and nowhere else.
`foundry_plan.py search` looks for the hardest honest arrangement; without it the chosen one is walked through every way there is.

A cell is three squares by three: '#' wall, '.' floor with a pipe under it, 'C' the same with a chest, 'E' where one comes in, 'X' the way on."""
import random, sys
from collections import deque
PLAN = ['###########X#',
        '#.G.G.D.S.G.#',
        '#G#G#.#G#.#.#',
        '#...G.S.D.G.#',
        '#D#.#D#G#D###',
        '#.S.#.G.GCS.#',
        '#G#####D#D#G#',
        '#.G.#...G.G.#',
        '#.###G#G#D#D#',
        '#.G.G.S.G.G.#',
        '#######E#####']
NX, NZ = 6, 5


def cells(rows): return {(x, z): c for z, r in enumerate(rows) for x, c in enumerate(r)}


def solve(rows, goal='X'):
    """the shortest way: how many times the lamp is touched, how many cells are walked, and every state that can be reached"""
    g = cells(rows); at = next(p for p, c in g.items() if c == 'E'); ok = lambda p, lit: g.get(p, '#') in '.ECX' or g.get(p) == 'G' and not lit or g.get(p) == 'D' and lit
    first = (at, True); best = {first: (0, 0)}; back = {first: None}; todo = [(0, 0, first)]; import heapq; end = None
    while todo:
        t, w, s = heapq.heappop(todo)
        if best[s] < (t, w): continue
        (x, z), lit = s
        if g[x, z] == goal and end is None: end = s
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            n = ((x, z), not lit) if g.get(q) == 'S' else (q, lit) if ok(q, lit) else None
            c = (t + (g.get(q) == 'S'), w + 1)
            if n and c < best.get(n, (99, 0)): best[n] = c; back[n] = s; heapq.heappush(todo, (*c, n))
    way = []; s = end
    while s: way.append(s); s = back[s]
    return best.get(end), way[::-1], best


def shut_in(rows):
    """states from which the way on can't be reached: there must be none (every step can be walked back, so this is only a check)"""
    _, _, best = solve(rows); return [s for s in best if solve([r if z != s[0][1] else r for z, r in enumerate(rows)])[0] is None]


def make(rng):
    w, h = NX * 2 + 1, NZ * 2 + 1; g = [['#'] * w for _ in range(h)]
    for j in range(NZ):
        for i in range(NX): g[j * 2 + 1][i * 2 + 1] = '.'
    edges = [((i, j), (i + 1, j)) for j in range(NZ) for i in range(NX - 1)] + [((i, j), (i, j + 1)) for j in range(NZ - 1) for i in range(NX)]; rng.shuffle(edges); own = {(i, j): (i, j) for i in range(NX) for j in range(NZ)}
    def root(a):
        while own[a] != a: a = own[a]
        return a
    for a, b in edges:
        tree = root(a) != root(b)
        if not tree and rng.random() > .42: continue
        own[root(a)] = root(b); g[a[1] + b[1] + 1][a[0] + b[0] + 1] = rng.choice('GGDD.')
    for i, j in rng.sample([(i, j) for i in range(NX) for j in range(NZ)], 5):                      # a brazier stands in a wall beside a room, never in the way
        around = [(i * 2 + 1 + dx, j * 2 + 1 + dz) for dx, dz in ((1, 0), (-1, 0), (0, -1))]; free = [(x, z) for x, z in around if g[z][x] == '#' and 0 < x < w - 1 and 0 < z < h - 1]
        if not free: return None
        x, z = rng.choice(free); g[z][x] = 'S'
    g[h - 1][rng.choice((5, 7))] = 'E'; g[0][rng.choice((1, 3, 9, 11))] = 'X'; i, j = rng.randrange(NX), rng.randrange(NZ); g[j * 2 + 1][i * 2 + 1] = 'C'; return [''.join(r) for r in g]


def search(seed, tries):
    rng = random.Random(seed); top = (0,); keep = None
    for _ in range(tries):
        r = make(rng)
        if not r: continue
        c, way, best = solve(r)
        if not c: continue
        chest, cw, _ = solve(r, 'C')
        if not chest or chest[0] < 4 or any(r[z][x] == 'C' for (x, z), _ in way): continue
        score = (c[0] * 3 + c[1] * .35 + len({p for p, _ in way}) * .1 + chest[0], c, chest)
        if score > top: top, keep = score, r
    return top, keep


if __name__ == '__main__':
    if sys.argv[1:2] == ['search']:
        from multiprocessing import Pool
        with Pool(4) as p: res = p.starmap(search, [(s, 400000) for s in range(20, 32)])
        for t, r in sorted(res, key=lambda q: q[0])[-3:]: print(t); print('\n'.join(r)); print()
    else:
        c, way, best = solve(PLAN); print('lamp touched', c[0], 'cells walked', c[1], 'states', len(best)); print(way); print('chest', solve(PLAN, 'C')[0])
