"""The Last Quays: every door, every terrace and the pier can be walked to from the road, and no door opens from the side."""
from pathlib import Path

ROWS = (Path(__file__).resolve().parents[2] / 'games/tbs/src/map/fab_last_quays/map.txt').read_text().split('\n')[1:]
G = [[int(c.split(':')[1], 16) for c in r.split()][:52] for r in ROWS if r][:50]


def reached():
    seen, todo = {(21, 1)}, [(21, 1)]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if 0 <= q[0] < 52 and 0 <= q[1] < 50 and q not in seen and G[q[1]][q[0]] != 255:
                seen.add(q)
                if G[q[1]][q[0]] == 0:
                    todo.append(q)
    return seen


def test_all_of_it_is_walked_to():
    seen = reached()
    assert all(G[z][x] == 255 or (x, z) in seen for z in range(50) for x in range(52))
    assert {G[z][x] for x, z in seen} >= {0, 1, 2, 3, 4, 5, 6, 7, 8}


def test_doors_open_from_the_south_only():
    for z in range(50):
        for x in range(52):
            if 2 <= G[z][x] <= 7:
                assert G[z][x - 1] == G[z][x + 1] == G[z - 1][x] == 255 and G[z + 1][x] == 0, (x, z)


def test_the_road_in_is_clear():
    assert all(G[z][21] == 0 for z in range(1, 11))


def test_the_planks_go_over_the_drowned_streets():
    """From the head of the pier to the left shore, the right shore and the boats, on the planks alone."""
    seen = reached()
    assert {(25, 24), (18, 35), (27, 37), (33, 41), (25, 44), (42, 12), (39, 23)} <= seen
