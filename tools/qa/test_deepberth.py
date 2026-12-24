"""Deep Berth (scene/zealandia.c, map_factory/deepberth.py): everything that can be stood on can be walked to, and every door has its ladder."""
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
G = [[int(c.split(':')[1], 16) for c in r.split()][:60] for r in (ROOT / 'games/tbs/src/map/fab_deepberth/map.txt').read_text().split('\n')[1:51]]


def reach():
    seen, q = {(30, 47)}, deque([(30, 47)])
    while q:
        x, z = q.popleft()
        for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if n not in seen and 0 <= n[0] < 60 and 0 <= n[1] < 50 and G[n[1]][n[0]] != 255:
                seen.add(n)
                if G[n[1]][n[0]] == 0: q.append(n)
    return seen


def test_no_ground_is_out_of_reach(): assert reach() == {(x, z) for z in range(50) for x in range(60) if G[z][x] != 255}


def test_every_door_is_come_to_from_below():
    seen = reach()
    for n in range(2, 10):
        at = [(x, z) for z in range(50) for x in range(60) if G[z][x] == n]; assert len(at) == 1 and (at[0][0], at[0][1] + 1) in seen and G[at[0][1] + 1][at[0][0]] == 0


def test_the_ship_the_far_shore_and_the_path_to_the_edge(): assert {(7, 22), (53, 38), (54, 15), (20, 12)} <= reach()
