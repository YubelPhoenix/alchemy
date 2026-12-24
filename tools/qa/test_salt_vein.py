"""The Salt-Vein Catacombs: whatever walls are melted or brought down, the way from the ladder to the note stays open, and nothing solid can be walked through."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'games/tbs/src'
SCENE = (SRC / 'scene/salt_vein.inc').read_text()
GRID = [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in (SRC / 'map/fab_salt_vein/map.txt').read_text().split('\n')[1:] if r]
WALLS = [tuple(map(int, m)) for m in re.findall(r'\{(\d+), (\d+), (\d), ([01])\}', SCENE.split('sSaltWalls[] = {')[1].split('};')[0])]


def reach(melted):
    open_ = {(x, z) for i in melted if not WALLS[i][3] for x in range(WALLS[i][0], WALLS[i][0] + WALLS[i][2]) for z in (WALLS[i][1], WALLS[i][1] + 1)}
    seen, todo = {(23, 52)}, [(23, 52)]
    while todo:
        x, z = todo.pop()
        for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if q not in seen and (GRID[q[1]][q[0]][1] == 0 or q in open_):
                seen.add(q); todo.append(q)
    return seen


def beside(seen, event):
    return any(GRID[z][x][1] == event and any(q in seen for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1))) for z in range(62) for x in range(62))


def test_the_way_through_never_closes():
    safe = [i for i, w in enumerate(WALLS) if not w[3]]
    assert len(WALLS) == 7 and [i for i, w in enumerate(WALLS) if w[3]] == [2, 4]
    assert not beside(reach([]), 44)
    for done in (safe, [0, 3, 5, 6], [1, 3, 5, 6], list(range(7))):
        seen = reach(done)
        assert beside(seen, 44) and beside(seen, 45) and beside(seen, 42)       # the note, the store, the children's letters


def test_what_is_looked_at_stands_in_the_way():
    shapes = [r.split('\t') for r in (SRC / 'map/fab_salt_vein/shapes.tsv').read_text().split('\n')[1:] if r]
    for z in range(62):
        for x in range(62):
            _, event, shape = GRID[z][x]
            if 40 <= event < 60:
                assert int(shapes[shape][1]) == 16, (x, z, event)


def test_douse_is_named_and_the_props_are_told_apart():
    text = (ROOT / 'games/tbs/text/en.po').read_text()
    say = lambda n: re.search(rf'msgctxt "{n}"\nmsgid "\d+"\nmsgstr (.*?)(?=\n\n|\Z)', text, re.S)[1]
    assert 'Douse' in say('MsgSaltMiaWalls') and 'melt' in say('MsgSaltWall') and 'cracked' in say('MsgSaltProp')


def test_a_win_is_counted_as_one():
    """The battle's result is how many were beaten, and Saltmaw is alone."""
    assert 'sequenceResult != 1)' in SCENE
    f = (SRC / 'battle/formations.c').read_text().split('[FORMATION_SALTMAW] = {')[1].split('\n    },')[0]
    assert '.maximumCounts = {1}' in f and '.memberIds = {ENEMY_ROW_SALTMAW}' in f
