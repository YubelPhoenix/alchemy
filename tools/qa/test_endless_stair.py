"""The Endless Stair (docs/nereth-places-and-story.md): one way down, darker by the step, and back."""
from pathlib import Path
from collections import deque
import re
R = Path(__file__).resolve().parents[2]/'games/tbs'; I = (R/'src/scene/endless_stair.inc').read_text(); L = (R/'src/scene/lower_world.c').read_text()
G = [[tuple(int(v, 16) for v in c.split(':')) for c in r.split()] for r in (R/'src/map/fab_endless_stair/map.txt').read_text().split('\n')[1:] if r]
def reach(a):
    seen, q = {a}, deque([a])
    while q:
        x, z = q.popleft()
        for n in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if n not in seen and 0 <= n[0] < 30 and 0 <= n[1] < 62 and G[n[1]][n[0]][1] != 255 and G[n[1]][n[0]][2] == 0: seen.add(n); q.append(n)
    return seen
def test_one_walk_from_the_crack_to_the_shore():
    s = reach((12, 4)); assert (24, 60) in s and any(G[z][x][1] == 2 for x, z in s) and any(G[z][x][1] == 1 for x, z in s)
    for mark in (61, 62): # every scene lies right across the way
        assert any(G[z][x][1] == mark for x, z in s)
def test_the_ends_meet():
    assert 'SCENE_EXIT(TUNNEL_RUINS_GREAT_STATUE_TO_LOWER_WORLD, EndlessStair, 1)' in (R/'src/scene/tunnel_ruins.c').read_text()
    assert 'SCENE_EXIT(LOWER_PASSAGE + 1, EndlessStair, 2)' in L and 'TunnelRuinsGreatStatue, TUNNEL_RUINS_GREAT_STATUE_FROM_LOWER_WORLD' in I
def test_it_only_gets_darker_until_the_view():
    v = {k: int(n) for k, n in re.findall(r'(STAIR_\w+) = (\d+)', I)}
    def dark(z):
        if z < v['STAIR_DARK_FROM']: return 0
        if z < v['STAIR_DARKEST_AT']: return (z-v['STAIR_DARK_FROM'])*v['STAIR_DARKEST']//(v['STAIR_DARKEST_AT']-v['STAIR_DARK_FROM'])
        if z < v['STAIR_MOON_FROM']: return v['STAIR_DARKEST']
        if z < v['STAIR_VIEW_AT']: return v['STAIR_DARKEST']-(z-v['STAIR_MOON_FROM'])*(v['STAIR_DARKEST']-v['STAIR_BY_MOONLIGHT'])//(v['STAIR_VIEW_AT']-v['STAIR_MOON_FROM'])
        return v['STAIR_BY_MOONLIGHT']
    d = [dark(z) for z in range(0, 992)]; k = v['STAIR_DARKEST_AT']
    assert d[:k] == sorted(d[:k]) and max(d) == v['STAIR_DARKEST'] <= 15 and d[k:] == sorted(d[k:], reverse=True)
def test_every_line_fits_and_is_used():
    t = re.findall(r'msgctxt "(MsgStair\w+)"\nmsgid "\d+"\nmsgstr "(.*)"', (R/'text/en.po').read_text()); assert len(t) == 15
    for n, m in t:
        assert n in ('MsgStairName', 'MsgStairLamp', 'MsgStairLampGaret', 'MsgStairTally', 'MsgStairOldLamp', 'MsgStairArrow') or n in I, n      # the lantern nobody could see and what the two brothers left are gone
        for pg in re.sub(r'\{end\w*\}', '', m).replace('\\"', '"').split('{page_break}'):
            ls = pg.split('\\n'); assert len(ls) <= 3 and max(map(len, ls)) <= 27, n
