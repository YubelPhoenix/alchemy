#!/usr/bin/env python3
"""Dungeon solvability check (static): can the party get from the start to the goal, solving puzzles as it goes?

    python3 solve.py PLAN.json [--json OUT]

PLAN.json:
  floors   {"f1": "path/to/spec.json", ...}            Map Factory specs; walkable = built collision not solid
  start    ["f1", x, y]                                 where the party arrives
  goal     ["f3", x, y]                                 what must be reached (the boss, the reward)
  links    [["f1", x, y, "f2", x, y], ...]              stairs and exits, both ways
  blocked  {"f1": [[x, y, w, h], ...]}                  cells closed at the start (high water, a fallen root)
  puzzles  [{"key", "floor", "at": [x, y] | null, "opens": {"f1": [[x, y, w, h]]}, "closes": {...},
             "requires": ["other_key", ...]}]
           `at` is the actor or spot the cast needs (reached when the party stands on or beside it); null means
           anywhere on that floor (Reveal). Solving opens and closes cells on any floor: one puzzle can drain
           water on another floor, which is how Hollow Roots' sluices work.

The search tries puzzles in every order the map allows (breadth first over the set solved so far), so it finds a
way if there is one and lists, when there is none, which puzzles were never reachable. Heights and slopes are not
modelled (walkable: not a blocked cell, and for the cave brush not its raised ring or void); the emulator has the
last word.
"""
import argparse, json, sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'map_factory'))


def load_grid(spec_path):
    import mapfab
    b = mapfab.Builder(mapfab.load_spec(str(spec_path))); m = b.build()
    def walkable(k):
        if m.layers[0][k][1] == mapfab.MB_WALL:
            return False
        own = m.owner[k]
        # The cave brush marks its raised ring and void solid; a placed native room keeps its own collision, so
        # there only a blocked cell is not walkable.
        return not m.solid[k] or (own is not None and own[2] != 'cavern')
    return {(x, y) for y in range(m.H) for x in range(m.W) if walkable(y * m.W + x)}


def cells(rects):
    out = set()
    for x, y, w, h in rects or []:
        out |= {(x + i, y + j) for i in range(w) for j in range(h)}
    return out


def walkable_now(base, plan, solved):
    walk = {f: set(g) for f, g in base.items()}
    for f, rects in (plan.get('blocked') or {}).items():
        walk[f] -= cells(rects)
    for p in plan['puzzles']:
        if p['key'] in solved:
            for f, rects in (p.get('opens') or {}).items():
                walk[f] |= cells(rects)
            for f, rects in (p.get('closes') or {}).items():
                walk[f] -= cells(rects)
    return walk


def reach(walk, plan):
    """Cells (floor, x, y) the party can reach from the start under the current walkable sets."""
    links = {}
    for a, ax, ay, b, bx, by in plan.get('links', []):
        links.setdefault((a, ax, ay), []).append((b, bx, by)); links.setdefault((b, bx, by), []).append((a, ax, ay))
    start = tuple(plan['start']); seen = {start}; todo = deque([start])
    while todo:
        f, x, y = todo.popleft()
        nxt = [(f, x + 1, y), (f, x - 1, y), (f, x, y + 1), (f, x, y - 1)] + links.get((f, x, y), [])
        for c in nxt:
            if c not in seen and (c[1], c[2]) in walk.get(c[0], ()):
                seen.add(c); todo.append(c)
    return seen


def can_cast(p, seen):
    if p.get('at') is None:
        return any(c[0] == p['floor'] for c in seen)
    x, y = p['at']
    return any((p['floor'], x + dx, y + dy) in seen for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))


def solve(plan, base):
    keys = [p['key'] for p in plan['puzzles']]
    start = frozenset(); todo = deque([(start, [])]); seen_states = {start}; ever = set()
    while todo:
        solved, order = todo.popleft()
        walk = walkable_now(base, plan, solved); seen = reach(walk, plan)
        if tuple(plan['goal']) in seen:
            return dict(solvable=True, order=order, unreachable=[])
        for p in plan['puzzles']:
            if p['key'] in solved or not set(p.get('requires', [])) <= solved or not can_cast(p, seen):
                continue
            ever.add(p['key'])
            nxt = solved | {p['key']}
            if nxt not in seen_states:
                seen_states.add(nxt); todo.append((nxt, order + [p['key']]))
    return dict(solvable=False, order=None, unreachable=[k for k in keys if k not in ever])


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('plan'); a.add_argument('--json')
    args = a.parse_args(argv)
    plan_path = Path(args.plan); plan = json.loads(plan_path.read_text())
    base = {f: load_grid((plan_path.parent / p) if not Path(p).is_absolute() else p) for f, p in plan['floors'].items()}
    r = solve(plan, base); r['evidence'] = 'STATIC (collision model; heights not modelled)'
    print(json.dumps(r, indent=1))
    if args.json:
        Path(args.json).write_text(json.dumps(r, indent=1))
    return 0 if r['solvable'] else 1


if __name__ == '__main__':
    sys.exit(main())
