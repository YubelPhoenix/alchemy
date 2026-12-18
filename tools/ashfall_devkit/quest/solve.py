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

The search tries puzzles in every order the map allows (breadth first over solved keys, changed cells and the player's current connected component), so it finds a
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


def reach(walk, plan, start=None):
    """Cells (floor, x, y) the party can reach from the start under the current walkable sets."""
    links = {}
    for a, ax, ay, b, bx, by in plan.get('links', []):
        links.setdefault((a, ax, ay), []).append((b, bx, by)); links.setdefault((b, bx, by), []).append((a, ax, ay))
    start = tuple(plan['start']) if start is None else tuple(start)
    if (start[1], start[2]) not in walk.get(start[0], ()):
        return set()
    seen = {start}; todo = deque([start])
    while todo:
        f, x, y = todo.popleft()
        nxt = [(f, x + 1, y), (f, x - 1, y), (f, x, y + 1), (f, x, y - 1)] + links.get((f, x, y), [])
        for c in nxt:
            if c not in seen and (c[1], c[2]) in walk.get(c[0], ()):
                seen.add(c); todo.append(c)
    return seen


def cast_cells(p, seen):
    """Possible standing cells. Explicit cast_from restricts direction/range for authored puzzles."""
    if 'cast_from' in p:
        return seen & {(p['floor'], x, y) for x, y in p['cast_from']}
    if p.get('at') is None:
        return {c for c in seen if c[0] == p['floor']}
    x, y = p['at']
    return seen & {(p['floor'], x + dx, y + dy) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))}


def can_cast(p, seen):
    return bool(cast_cells(p, seen))


def solve(plan, base):
    """Search actual post-cast components, not the original entrance. Apply state changes in cast order.

    This is still a static, one-use puzzle model: no forced displacement, heights, resources or combat.
    A cast that removes the player's standing cell requires an explicit future displacement model.
    """
    keys = [p['key'] for p in plan['puzzles']]
    if len(set(keys)) != len(keys):
        raise ValueError('duplicate puzzle keys')
    for p in plan['puzzles']:
        if p['floor'] not in base or not set(p.get('requires', [])) <= set(keys):
            raise ValueError(f"unknown floor or prerequisite for {p['key']}")
    required = set(plan.get('goal_requires', []))
    if not required <= set(keys):
        raise ValueError('unknown goal prerequisite')
    initial = walkable_now(base, plan, frozenset())
    def fingerprint(walk):
        return tuple((f, frozenset(g)) for f, g in sorted(walk.items()))
    seen = reach(initial, plan)
    if not seen:
        return dict(solvable=False, order=None, unreachable=keys, reason='blocked start')
    todo = deque([(frozenset(), [], initial, seen, [])]); visited = {(frozenset(), fingerprint(initial), min(seen))}
    ever = set(); dead_ends = 0
    while todo:
        solved, order, walk, seen, stands = todo.popleft()
        if tuple(plan['goal']) in seen and required <= solved:
            return dict(solvable=True, order=order, unreachable=[], cast_positions=stands, states=len(visited))
        for p in plan['puzzles']:
            if p['key'] in solved or not set(p.get('requires', [])) <= solved:
                continue
            positions = cast_cells(p, seen)
            if not positions:
                continue
            ever.add(p['key'])
            changed = {f: set(g) for f, g in walk.items()}
            for f, rects in (p.get('opens') or {}).items():
                changed[f] |= cells(rects)
            for f, rects in (p.get('closes') or {}).items():
                changed[f] -= cells(rects)
            nxt = solved | {p['key']}; fp = fingerprint(changed)
            # Different standing cells can land in different disconnected components after a cast.
            # Only expand each distinct component once, and never teleport across the newly closed gate.
            remaining = set(positions)
            while remaining:
                pos = min(remaining); component = reach(changed, plan, pos)
                remaining -= component | {pos}
                if not component:
                    dead_ends += 1
                    continue
                state = (nxt, fp, min(component))
                if state not in visited:
                    visited.add(state)
                    todo.append((nxt, order + [p['key']], changed, component, stands + [list(pos)]))
    return dict(solvable=False, order=None, unreachable=[k for k in keys if k not in ever], states=len(visited), closed_cast_positions=dead_ends)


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
