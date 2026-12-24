"""Mirehaven: every door leads in and out, everybody can be reached, the pier is walked and the water is not, and the letter goes one way round."""
import re
from collections import deque
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; S = ROOT/'games/tbs/src'; INC = (S/'scene/mirehaven.inc').read_text(); BLEAK = (S/'scene/bleakwatch.inc').read_text(); PO = (ROOT/'games/tbs/text/en.po').read_text()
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
def people(name): return [(s, int(x)//16, int(z)//16) for s, x, z in re.findall(r'(SPRITE_NERETH_\w+)(?:, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND)?, (?:PIXELS\()?(\d+)\)?,(?: 0,)? (?:PIXELS\()?(\d+)', rows(name))]
beside = lambda seen, x, z: any((x+a, z+b) in seen for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1)))

def test_village_can_be_walked():
    g = grid('fab_mirehaven'); at = spots('sMireEntrances'); seen = reach(g, at[0][1:]); doors = {g[z][x]: (x, z) for z in range(42) for x in range(46) if 1 <= g[z][x] <= 5}
    assert set(doors) == {1, 2, 3, 4, 5} and all(d in seen for d in doors.values())
    for n, x, z in at: assert (x, z) in seen and g[z][x] == 0 and (n == 1 or (x, z-1) == doors[n]), n
    who = people('sMireActors'); assert len(who) == 7
    for s, x, z in who: assert beside(seen, x, z) and g[z][x] == 0, s
    assert all((x, z) in seen for x in range(17, 37) for z in (25, 26)) and not any((x, z) in seen for x in range(19, 30) for z in (24, 28)) and not any((x, 0) in seen for x in range(46))

def test_rooms_can_be_walked():
    g = grid('fab_mirehaven_rooms'); who = people('sMireRoomActors'); met = set()
    for n, x, z in spots('sMireRoomEntrances'):
        seen = reach(g, (x, z)); assert g[z][x] == 0 and {g[b][a] for a, b in seen if g[b][a]} == ({2, 6} if n in (2, 6) else {n}), n        # 6: the hole in Tilly's floor
        met |= {s for s, a, b in who if beside(seen, a, b) and g[b][a] == 0}
    assert len(who) == 5 and met == {s for s, *_ in who}

def test_a_shut_door_turns_the_party_back():
    """A step event that leaves the leader on its square runs again every frame."""
    assert 'Bleak_TurnBack(MsgMireNobody)' in INC and 'Bleak_TurnBack(MsgBleakGate)' in BLEAK
    for t in (INC, BLEAK, (S/'scene/weighhouse.inc').read_text()): assert not re.search(r'\{TRIGGER_STEP,[^}]*(FIND_MESSAGE|MSGNO)', t)

def test_letter_goes_there_and_back():
    f = lambda t, name: t[t.index(f'static void {name}(void) {{'):].split('\n}\n')[0]
    assert 'GameFlag_Set(FLAG_MIRE_LETTER)' in f(INC, 'Mire_TalkNan') and 'GameFlag_Set(FLAG_MIRE_DELIVERED)' in f(INC, 'Mire_GiveLetter') and 'GameFlag_Get(FLAG_MIRE_LETTER)) Mire_GiveLetter()' in f(BLEAK, 'Bleak_TalkOldRaker')
    for m in set(re.findall(r'MsgMire\w+', INC + BLEAK)): assert f'msgctxt "{m}"' in PO, m
