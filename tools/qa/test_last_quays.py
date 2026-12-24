"""The Last Quays: every door, every terrace and the pier can be walked to from the road, and no door opens from the side."""
from pathlib import Path

ROWS = (Path(__file__).resolve().parents[2] / 'games/tbs/src/map/fab_last_quays/map.txt').read_text().split('\n')[1:]
G = [[int(c.split(':')[1], 16) for c in r.split()][:56] for r in ROWS if r][:52]


def reached():
    seen, todo = {(28, 1)}, [(28, 1)]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if 0 <= q[0] < 56 and 0 <= q[1] < 52 and q not in seen and G[q[1]][q[0]] != 255:
                seen.add(q)
                if G[q[1]][q[0]] == 0:
                    todo.append(q)
    return seen


def test_all_of_it_is_walked_to():
    seen = reached()
    assert all(G[z][x] == 255 or (x, z) in seen for z in range(52) for x in range(56))
    assert {G[z][x] for x, z in seen} >= {0, 1, 2, 3, 4, 5, 6, 7, 8}


def test_doors_open_from_the_south_only():
    for z in range(52):
        for x in range(56):
            if 2 <= G[z][x] <= 7:
                assert G[z][x - 1] == G[z][x + 1] == G[z - 1][x] == 255 and G[z + 1][x] == 0, (x, z)


def test_the_road_in_is_clear():
    assert all(G[z][28] == 0 for z in range(1, 14))
