#!/usr/bin/env python3
"""The Cathedral of the Unsetting Flame, the nave's plan. One beam of the false sun comes in through the west window. Mirrors on stands turn it; ice that it touches melts for
good, and some of the mirrors stand behind ice. `cathedral_plan.py search` looks for the hardest honest arrangement; without it the chosen one is walked through every way there is:
how long the shortest way is, and that nobody can be shut in.

A cell is three squares by three. '#' wall, 'o' pillar (stops light and feet), '.' floor, '*' ice, '/' and '\\\\' mirrors as they stand at first, 'S' where one comes in, 'X' the great door, which opens once all three lamps ('L') have had the light on them, '=' an iron grille: light goes through, people do not."""
import random
import sys
from collections import deque
PLAN = ['######X######',
        '#./.#...#.\\L#',
        '#L./*...*...#',
        '#\\..#...#...#',
        '###=##.###=##',
        '...\\........#',
        '###=##.###=##',
        '#...#...#...#',
        '#L.\\*...*.\\.#',
        '#...#...#...#',
        '######S######']
BEAM = (-1, 5, 1, 0)                                                  # it comes from the west, along this row
TURN = {('/', 1, 0): (0, -1), ('/', -1, 0): (0, 1), ('/', 0, 1): (-1, 0), ('/', 0, -1): (1, 0), ('\\', 1, 0): (0, 1), ('\\', -1, 0): (0, -1), ('\\', 0, 1): (1, 0), ('\\', 0, -1): (-1, 0)}


class Nave:
    def __init__(self, rows):
        self.h, self.w = len(rows), len(rows[0]); self.g = {(x, z): c for z, r in enumerate(rows) for x, c in enumerate(r)}
        self.mirrors = tuple(p for p, c in self.g.items() if c in '/\\'); self.ice = tuple(p for p, c in self.g.items() if c == '*'); self.lamps = frozenset(p for p, c in self.g.items() if c == 'L'); self.start = next(p for p, c in self.g.items() if c == 'S'); self.door = next(p for p, c in self.g.items() if c == 'X')
        self.solid = {p for p, c in self.g.items() if c in '#o'}; self.grille = {p for p, c in self.g.items() if c == '='}

    def light(self, turned, melted):
        """the beam's cells, and all the ice gone that it reaches"""
        x, z, dx, dz = BEAM; path, seen = [], set(); melted = set(melted)
        while True:
            x, z = x + dx, z + dz
            if (x, z) not in self.g or (x, z) in self.solid or (x, z, dx, dz) in seen: break
            seen.add((x, z, dx, dz)); path.append((x, z))
            if (x, z) in self.ice: melted.add((x, z))
            if (x, z) in self.lamps: melted.add((x, z)); break
            if (x, z) == self.door: break
            if (x, z) in self.mirrors:
                c = self.g[x, z]; c = c if not turned >> self.mirrors.index((x, z)) & 1 else {'/': '\\', '\\': '/'}[c]; dx, dz = TURN[c, dx, dz]
        return path, frozenset(melted)

    def reach(self, at, melted):
        seen, todo = {at}, [at]
        while todo:
            x, z = todo.pop()
            for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if q in self.g and q not in seen and q not in self.solid and q not in self.grille and q not in self.mirrors and q not in self.lamps and q != self.door and (q not in self.ice or q in melted): seen.add(q); todo.append(q)
        return seen

    def solve(self):
        _, m = self.light(0, ()); first = (0, m); seen = {first: None}; todo = deque([first]); goal = None; reachs = {}
        while todo:
            s = todo.popleft(); t, m = s; r = reachs.get(m) or reachs.setdefault(m, self.reach(self.start, m))
            if self.lamps <= m:
                goal = goal or s; continue
            for i, (x, z) in enumerate(self.mirrors):
                if any(q in r for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1))):
                    n = t ^ 1 << i; n = (n, self.light(n, m)[1])
                    if n not in seen: seen[n] = (s, i); todo.append(n)
        if not goal: return None
        way, s = [], goal
        while seen[s]: s, i = seen[s]; way.append(self.mirrors[i])
        return way[::-1], len(seen)                                    # a turn can be turned back and ice never comes again, so whatever can be done at first can be done always


ARCH = ['######X######',
        '#...#...#...#',
        '#...*...*...#',
        '#.=.#...#.=.#',
        '##=###.###=##',
        '.............',
        '##=###.###=##',
        '#...#...#...#',
        '#...*...*...#',
        '#...#...#...#',
        '######S######']
ARCH = [r.replace('.=.#...#.=.', '...#...#...') for r in ARCH]


def worth(nave):
    s = nave.solve()
    if not s: return 0, None
    way, states = s; used = len(set(way)); r0 = nave.reach(nave.start, nave.light(0, ())[1]); near = lambda q, r: any(c in r for c in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)))
    shut = sum(not near(q, r0) for q in set(way)); again = len(way) - used                 # going back to one already turned is the best of it
    return len(way) + used + shut * 3 + min(4, again) * 1.5 - (len(nave.mirrors) - used) * 1.5, (len(way), used, shut, states)


def search(seconds=60, seed=1):
    """from a layout to a better one, a square at a time"""
    import time
    rng = random.Random(seed); end = time.time() + seconds; arch = [list(r) for r in ARCH]; arch[5][12] = '#'; best = 0
    free = [(x, z) for z in range(1, 10) for x in range(1, 12) if arch[z][x] == '.' and (x, z) not in ((6, 9), (6, 1))]; walls = [(x, z) for z in (4, 6) for x in (1, 2, 3, 9, 10, 11)]; rooms = {q: (q[0] > 6) + 2 * (q[1] > 5) for q in free if q[0] < 4 and q[1] != 5 or q[0] > 8 and q[1] != 5}

    def make(m, l, w):
        g = [r[:] for r in arch]
        for x, z in walls: g[z][x] = '#'
        for x, z in w: g[z][x] = '='
        for (x, z), c in m.items(): g[z][x] = c
        for x, z in l: g[z][x] = 'L'
        return Nave([''.join(r) for r in g])
    while time.time() < end:
        m = {q: rng.choice('/\\') for q in rng.sample(free, 7)}; l = []
        for k in rng.sample(range(4), 3): l.append(rng.choice([q for q in rooms if rooms[q] == k and q not in m]))
        w = [rng.choice([q for q in walls if (q[0] > 6) == a and q[1] == b]) for a in (0, 1) for b in (4, 6)]; now, _ = worth(make(m, l, w)); still = 0
        while still < 260 and time.time() < end:
            m2, l2, w2 = dict(m), list(l), list(w); k = rng.random()
            if k < .5: q = rng.choice(list(m2)); c = m2.pop(q); m2[rng.choice([f for f in free if f not in m2 and f not in l2])] = c
            elif k < .62: q = rng.choice(list(m2)); m2[q] = '/' if m2[q] == '\\' else '\\'
            elif k < .82: i = rng.randrange(3); o = [q for q in rooms if rooms[q] == rooms[l2[i]] and q not in m2]; l2[i] = rng.choice(o)
            else: i = rng.randrange(4); w2[i] = rng.choice([q for q in walls if (q[0] > 6) == (w2[i][0] > 6) and q[1] == w2[i][1]])
            if len(set(l2)) < 3: continue
            nave = make(m2, l2, w2); v, info = worth(nave); still += 1
            if v >= now:
                if v > now: still = 0
                m, l, w, now = m2, l2, w2, v
                if v > best: best = v; print(round(v, 1), 'turns %d, mirrors used %d, behind ice %d, states %d' % info); print('\n'.join(''.join(nave.g[x, z] for x in range(nave.w)) for z in range(nave.h)), flush=True)


if __name__ == '__main__':
    if sys.argv[1:2] == ['search']: search(int(sys.argv[2]), int(sys.argv[3]))
    else:
        nave = Nave(PLAN); way, states = nave.solve(); print('the shortest way:', len(way), 'turns', way, '|', states, 'states; a turn can be undone and ice does not come back, so nobody can be shut in')
        for i, m in enumerate(nave.mirrors): print(i, m, nave.g[m], end='; ')
