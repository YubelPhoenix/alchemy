"""Bleakwatch: every door leads in and out, everybody can be reached, and the first part of its story is in order."""
import re, sys
from collections import deque
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; S = ROOT/'games/tbs/src'; INC = (S/'scene/bleakwatch.inc').read_text(); PO = (ROOT/'games/tbs/text/en.po').read_text()
def grid(n): return [[int(c.split(':')[1], 16) for c in r.split()] for r in (S/f'map/{n}/map.txt').read_text().split('\n')[1:] if r]
def reach(g, a):
    seen, q = {a}, deque([a])
    while q:
        x, z = q.popleft()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if 0 <= c[0] < 64 and 0 <= c[1] < 64 and c not in seen and g[c[1]][c[0]] < 40: seen.add(c); q.append(c)
    return seen
def rows(name): return re.search(name+r'\[\] = \{(.*?)\n\};', INC, re.S)[1]
def spots(name): return [(int(n), int(x)//16, int(z)//16) for n, x, z in re.findall(r'BLEAK_IN\((\d), (\d+), (\d+),', rows(name))]
def people(name): return [(s, int(x)//16, int(z)//16) for s, x, z in re.findall(r'(?:MERCY_PERSON\(|\{)(SPRITE_NERETH_(?!SALT_WARDEN)\w+), (?:FLAG_\w+, MOVEMENT_TYPE_STAND, PIXELS\()?(\d+)\)?,(?: 0,)? (?:PIXELS\()?(\d+)', rows(name))]
beside = lambda seen, x, z: any((x+a, z+b) in seen for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1)))

def test_town_can_be_walked():
    g = grid('fab_bleakwatch'); at = spots('sBleakEntrances'); seen = reach(g, at[0][1:]); doors = {g[z][x]: (x, z) for z in range(42) for x in range(46) if 1 <= g[z][x] <= 5}
    assert set(doors) == {1, 2, 3, 4, 5} and all(d in seen for d in doors.values())
    for n, x, z in at: assert (x, z) in seen and g[z][x] == 0 and (n in (1, 6, 7) or abs(x-doors[n][0])+abs(z-doors[n][1]) == 1), n
    for s, x, z in people('sBleakActors'): assert beside(seen, x, z) and g[z][x] == 0, s
    for n in (50, 51, 52, 53): assert any(beside(seen, x, z) for z in range(42) for x in range(46) if g[z][x] == n), n

def test_rooms_can_be_walked():
    g = grid('fab_bleakwatch_rooms'); who = people('sBleakRoomActors'); met = set()
    for n, x, z in spots('sBleakRoomEntrances'):
        seen = reach(g, (x, z)); assert g[z][x] == 0 and {g[b][a] for a, b in seen if g[b][a]} == {n}, n                # each room has its own door and no other
        met |= {s for s, a, b in who if beside(seen, a, b)}
    assert met == {s for s, *_ in who}

def test_nobody_wears_the_same_face():
    used = [s for n in ('sBleakActors', 'sBleakRoomActors') for s, *_ in people(n)]; assert len(set(used)) == len(used) == 9 and INC.count('{SPRITE_NERETH_SALT_WARDEN,') == 2

def test_story_is_in_order():
    f = lambda name: INC[INC.index(f'static void {name}(void)'):].split('\n}\n')[0]
    assert '!GameFlag_Get(FLAG_BLEAK_LETTERS)' in f('Bleak_TalkOldRaker') and '!GameFlag_Get(FLAG_BLEAK_SAME_HAND)' in f('Bleak_TalkCorvus') and 'GameFlag_Get(FLAG_BLEAK_ASKED) && !GameFlag_Get(FLAG_BLEAK_KNOWN)' in f('Bleak_ReadCorvus')
    for m in set(re.findall(r'MsgBleak\w+', INC)): assert f'msgctxt "{m}"' in PO, m
    for t in re.findall(r'msgctxt "MsgBleak\w+"\nmsgid "\d+"\nmsgstr "(.*)"', PO): assert 'actor_name' not in t                # an unset name breaks the window

def test_the_ninth_place_has_its_own_flag():
    h = (ROOT/'games/tbs/include/ashfall_lower_world.h').read_text(); assert 'LOWER_BLEAKWATCH, LOWER_MIREHAVEN, LOWER_THRESHOLD,\n  LOWER_DEEP_BERTH, LOWER_SHOAL_MARKET, LOWER_LOCKWORKS, LOWER_PLACE_COUNT' in h and '(place) < 8 ?' in h
    for f in ('scene/lower_world.c', 'field/story_scenes.c', 'overworld/event_commands/world_map.c'): assert 'FLAG_LOWER_WORLD_FOUND_FIRST +' not in (S/f).read_text() and 'LOWER_WORLD_FOUND_FLAG(' in (S/f).read_text()
