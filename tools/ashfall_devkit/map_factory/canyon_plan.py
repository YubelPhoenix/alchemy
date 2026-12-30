#!/usr/bin/env python3
"""Keres's canyon in Namaris, the plan. Ledges over a drop. There is one rope: it goes over any gap that has posts, and comes off again only at the end where it was
knotted. A stone that has been pushed over stays, and is a way for good. `canyon_plan.py` tries every order: nobody can be shut in, and it says how long the shortest way is.

Rows are counted from the north. A gap's posts stand on the rows either side of it."""
from collections import deque
W, H = 46, 54
#         left, top, right, bottom of the ground
LEDGES = {'south': (5, 44, 41, 53), 'west': (4, 30, 14, 37), 'middle': (18, 30, 29, 37), 'east': (33, 30, 42, 37), 'far_west': (4, 16, 14, 23), 'heart': (18, 16, 29, 23), 'far_east': (33, 16, 42, 23), 'north': (13, 2, 34, 9)}
#         where the rope can go: the ledge where it is knotted, the other one, the left square of the bridge, the ledge's last row to the north
ROPES = {'south_west': ('south', 'west', 6, 36), 'south_east': ('south', 'east', 36, 36), 'west_up': ('west', 'far_west', 6, 22), 'east_up': ('east', 'far_east', 36, 22), 'heart_up': ('heart', 'north', 22, 8)}
#         a stone: the ledge it stands on, the ledge it falls to, where it stands, the way it makes (left, top, wide, high)
STONES = {'west_south': ('west', 'south', (11, 35), (11, 37, 2, 7)), 'far_west_heart': ('far_west', 'heart', (12, 19), (14, 19, 4, 2)), 'heart_south': ('heart', 'middle', (26, 21), (26, 23, 2, 7)),
          'middle_west': ('middle', 'west', (19, 32), (14, 32, 4, 2)), 'middle_east': ('middle', 'east', (28, 32), (29, 32, 4, 2))}
CHESTS = (('east', 40, 35), ('middle', 23, 31), ('far_west', 6, 17))
WICK = ('far_east', 38, 18)
GAP = 7                                                                # rows of nothing between one ledge and the next


def reach(at, rope, down):
    """the ledges somebody at `at` can walk to"""
    seen, todo = {at}, [at]
    while todo:
        q = todo.pop()
        for a, b in ([ROPES[rope][:2]] if rope in ROPES else []) + [STONES[s][:2] for s in down]:
            for x, y in ((a, b), (b, a)):
                if x == q and y not in seen: seen.add(y); todo.append(y)
    return frozenset(seen)


def moves(s):
    at, rope, down = s; r = reach(at, rope, down); out = []
    for k, (a, b, *_) in STONES.items():
        if k not in down and a in r: out.append(('push ' + k, (a, rope, down | {k})))
    if rope == 'held':
        for k, (a, *_) in ROPES.items():
            if a in r: out.append(('tie ' + k, (a, k, down)))
    elif ROPES[rope][0] in r: out.append(('untie ' + rope, (ROPES[rope][0], 'held', down)))
    return out


def solve(goal):
    # she left one bridge up
    start = ('south', 'south_east', frozenset()); seen = {start: None}; todo = deque([start]); first = None
    while todo:
        s = todo.popleft()
        if first is None and goal in reach(*s): first = s
        for name, t in moves(s):
            if t not in seen: seen[t] = (s, name); todo.append(t)
    path, s = [], first
    while seen[s]: s, name = seen[s][0], seen[s][1]; path.append(name)
    back = {t: [] for t in seen}
    for s in seen:
        for _, t in moves(s): back[t].append(s)
    ok, todo = {s for s in seen if goal in reach(*s)}, [s for s in seen if goal in reach(*s)]
    while todo:
        for p in back[todo.pop()]:
            if p not in ok: ok.add(p); todo.append(p)
    return path[::-1], len(seen), len(seen) - len(ok)


if __name__ == '__main__':
    for goal in ('north', 'far_east', 'east'):
        p, n, stuck = solve(goal); print(goal, len(p), 'steps:', ', '.join(p), '|', n, 'states,', stuck, 'shut in')
