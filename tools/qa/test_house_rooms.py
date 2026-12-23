"""The ten houses of Blackmere, Veilrest and the Parish (tools/ashfall_devkit/map_factory/house_rooms.py)."""
from collections import Counter
from pathlib import Path
import re, sys
import pytest
R = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R/'tools/ashfall_devkit/map_factory')]
import house_rooms as h
D = h.Donor(); S = (R/'games/tbs/src/scene/gaol.c').read_text()
SCENE = {'BlackmereHome': 'home', 'BlackmereFamilyHome': 'familyhome', 'BlackmereWorkshop': 'workshop', 'BlackmereDepot': 'depot'}
@pytest.mark.parametrize('name', h.HOUSES)
def test_house(name):
    make, folder = h.HOUSES[name]; s, at, _ = make(D); h.finish(s)
    rows = [l.split() for l in (R/f'games/tbs/src/map/map_editor_{folder}/map.txt').read_text().splitlines()[1:]]
    assert rows[:s.H] == [['%x:%x:%x' % s.grid[x, z] for x in range(s.W*2)] for z in range(s.H)]          # the game has what the tool makes
    key = SCENE.get(name) or name[0].lower()+name[1:]
    e = [int(v) for v in re.search(key+r'Entrances\[\]=\{\{1,CONDITION_ALWAYS,(\d+),0,(\d+)', S).groups()]
    b = S[S.index(f'ActorTemplate {key}Actors[]'):]; b = b[:b.index('SCENE_TABLE_END')]
    who = [(int(x), int(z)) for x, z in re.findall(r'PIXELS\((\d+)\),0,PIXELS\((\d+)\)', b)]
    assert tuple(e) == s.spot(at['door'][0]*16+16, at['door'][1]*16+8) and who and len(set(who)) == len(who)
    for x, z in who+[tuple(e)]: assert (x//16, z//16) in s.seen
    # Not the original room: no single shift of it covers half of the walls, floor and furniture.
    v = Counter()
    for l in (0, 1):
        where = {}
        for (z, x), m in __import__('numpy').ndenumerate(D.lay[l][:, :, 0]): where.setdefault(int(m), []).append((x, z))
        for (z, x), m in __import__('numpy').ndenumerate(s.art[l]):
            if m not in (D.blank[l], D.blank[l] ^ 4096):
                for a, c in where.get(int(m), ()): v[a-x, c-z] += 1
    total = sum(int((s.art[l] & 4095 != D.blank[l]).sum()) for l in (0, 1)); assert max(v.values(), default=0) < total*.7

import moonlight_rooms as m
MOON = m.donor(); T = (R/'games/tbs/src/scene/nythera_scene_tables.inc').read_text()
@pytest.mark.parametrize('name', m.HOMES)
def test_moonlight_home(name):
    make, folder = m.HOMES[name]; s, at = make(MOON); h.finish(s); at = m.places(s, at)
    rows = [l.split() for l in (R/f'games/tbs/src/map/fab_moonlight_{folder}/map.txt').read_text().splitlines()[1:]]
    assert rows[:s.H] == [['%x:%x:%x' % s.grid[x, z] for x in range(s.W*2)] for z in range(s.H)]
    e = tuple(int(v) for v in re.search('sNorthroadMoonlight'+name+r'Entrances\[\] = \{\n\{ 1, CONDITION_ALWAYS, (\d+), 0, (\d+)', T).groups())
    w = tuple(int(v) for v in re.search('sNorthroadMoonlight'+name+r'Actors\[\] = \{\n[^\n]*?PIXELS\((\d+)\), PIXELS\(0\), PIXELS\((\d+)\)', T).groups())
    assert e == at['door'] and [w] == at['who'] and all((x//16, z//16) in s.seen for x, z in (e, w))
