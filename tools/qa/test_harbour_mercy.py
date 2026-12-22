"""Harbour Mercy (R664): reached from its marker, left the same way, everybody in reach; the saved recovery entrance keeps its number."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/worldforge'), str(ROOT/'tools/ashfall_devkit/runner')]
S = ROOT/'games/tbs/src'; INC = (S/'scene/harbour_mercy.inc').read_text(); LW = (S/'scene/lower_world.c').read_text(); W, H = 23, 24
G = [[[int(v, 16) for v in c.split(':')] for c in l.split()] for l in (S/'map/fab_harbour_mercy/map.txt').read_text().splitlines()[1:]]
def reach(s, block):
    seen, q = {s}, [s]
    while q:
        x, z = q.pop()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if 0 <= c[0] < W and 0 <= c[1] < H and c not in seen and c not in block and G[c[1]][c[0]][1] in (0, 1): seen.add(c); q.append(c)
    return seen
PEOPLE = [(int(a)//16, int(b)//16) for a, b in re.findall(r'MERCY_PERSON\(SPRITE_\w+, (\d+), (\d+)', INC)]
def test_ground():
    a, b = map(int, re.search(r'\{1, CONDITION_ALWAYS, (\d+), 0, (\d+)', INC).groups()); s = (a//16, b//16); r = reach(s, PEOPLE); assert len(PEOPLE) == 4
    assert {(x, z) for z in range(H) for x in range(W) if G[z][x][1] == 0}-set(PEOPLE) <= r and any(G[z][x][1] == 1 for x, z in r)
    for x, z in PEOPLE: assert G[z][x][1] == 0 and r & {(x+1, z), (x-1, z), (x, z+1), (x, z-1)}
    assert [(x, z) for z in range(H) for x in range(W) if G[z][x][1] == 50] == [(15, 17), (16, 17)] and {(15, 18), (16, 18)} <= r
def test_the_marker_and_the_way_back():
    import nereth_landings as L
    x, z = (int(re.search(r'HARBOUR_MERCY_%s (\d+)' % k, INC)[1]) for k in 'XZ'); _, g, pads = L.run(); at = lambda a, b: int(g['wl'][b//4, (a-5120)//4]); land = at(x, z+28); assert land and at(x, z) == land
    assert any(int(g['wl'][p[1], p[0]]) == land and abs(5120+4*p[0]-x)+abs(4*p[1]-z) > 60 for p in pads)                 # the ship lands clear of the door
    assert 'BACK(LOWER_HARBOUR_MERCY, HARBOUR_MERCY_X, HARBOUR_MERCY_Z + 28)' in LW and 'SCENE_EXIT(LOWER_HARBOUR_MERCY + 1, HarbourMercy, 1)' in LW and 'SCENE_EXIT(1, LowerWorld, LOWER_WORLD_FROM(LOWER_HARBOUR_MERCY))' in INC
def test_numbers_saves_already_hold():
    h = (ROOT/'games/tbs/include/ashfall_lower_world.h').read_text(); e = re.search(r'enum LowerWorldPlace \{(.*?)\}', h, re.S)[1]; names = [v.strip() for v in e.split(',')]; assert names[7:] == ['LOWER_HARBOUR_MERCY', 'LOWER_PLACE_COUNT']
    back = lambda p: 200+p+(p >= 7); assert '(LOWER_WORLD_FROM_FIRST + (place) + ((place) >= 7))' in h and '#define LOWER_WORLD_RECOVERY_ENTRANCE (LOWER_WORLD_FROM_FIRST + 7)' in h and [back(p) for p in range(8)] == [200, 201, 202, 203, 204, 205, 206, 208]
    acts = re.search(r'sActors\[\] = \{(.*?)\};', LW, re.S)[1]; assert acts.count('PLACE(') == 8 and acts.rindex('HARBOUR_MERCY_X') > acts.rindex('SEPULCHER_X')
    rows = [l for l in (S/'field/scenes.s').read_text().splitlines() if l.startswith('\tscene ')]; assert rows[-1].startswith('\tscene HarbourMercy') and rows[-2].startswith('\tscene LowerWorld')
    assert 'SceneId_HarbourMercy) return 1;' in (S/'field/ashfall_worlds.c').read_text()
