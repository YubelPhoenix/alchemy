"""The Weighhouse: its rooms join up, its guards can be passed, and its story is in order."""
import re
from collections import deque
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; S = ROOT/'games/tbs/src'; INC = (S/'scene/weighhouse.inc').read_text(); BLEAK = (S/'scene/bleakwatch.inc').read_text(); PO = (ROOT/'games/tbs/text/en.po').read_text()
G = [[int(c.split(':')[1], 16) for c in r.split()] for r in (S/'map/fab_weighhouse/map.txt').read_text().split('\n')[1:] if r]
CLOAK, OPEN = 0xfb, {0, 1, 60, 61, 0xfb}
def reach(a, shut=()):
    seen, q = {a}, deque([a])
    while q:
        x, z = q.popleft()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if c not in seen and c not in shut and G[c[1]][c[0]] in OPEN: seen.add(c); q.append(c)
    return seen
people = [(s, int(x)//16, int(z)//16) for s, x, z in re.findall(r'(?:MERCY_PERSON|WEIGHED)\((SPRITE_\w+), (\d+), (\d+),', INC)] + [(s, int(x)//16, int(z)//16) for s, x, z in re.findall(r'\{(SPRITE_\w+), CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS\((\d+)\), 0, PIXELS\((\d+)\)', INC)]
HARROW, DOOR = (8, 27), (19, 38)

def test_every_room_joins_up():
    seen = reach(DOOR)
    for s, x, z in people: assert G[z][x] in OPEN and any((x+a, z+b) in seen for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1))), s
    for n in (40, 41, 42, 43): assert any((x, z+1) in seen for z in range(44) for x in range(38) if G[z][x] == n), n
    assert not any(G[z][x] in OPEN and (x, z) not in seen for z in range(44) for x in range(38))

def test_the_nine_are_behind_harrow_and_the_ledger_is_not():
    seen = reach(DOOR, {HARROW}); nine = [p for p in people if 'WARDEN' not in p[0]]
    assert len(nine) == 9 == len({s for s, *_ in nine}) and not any((x, z) in seen for _, x, z in nine)
    assert any((x, z+1) in seen for z in range(44) for x in range(38) if G[z][x] == 40)

def test_guards_can_be_passed():
    """In the dark all the way past each, or in the time he looks elsewhere at a walk of one pixel a frame."""
    first = {(x, z) for z in range(44) for x in range(38) if G[z][x] == CLOAK}
    assert all((x, 34) in first for x in range(21, 32)) and all((x, 23) in first for x in range(15, 28)) and all((15, z) in first for z in range(16, 24)) and all((x, 16) in first for x in range(15, 23))
    turns = [[(f, int(n)) for f, n in re.findall(r'\{FACING_(\w+), (\d+)\}', r)] for r in re.search(r'sWeighTurns.*?= \{(.*?)\n\};', INC, re.S)[1].strip().split('\n')]
    assert max(n for f, n in turns[0] if f == 'NORTH') >= 200 and sum(n for f, n in turns[1] if f in ('SOUTH', 'WEST')) >= 200

def test_story_is_in_order():
    f = lambda t, name: t[t.index(f'static void {name}(void) {{'):].split('\n}\n')[0]
    assert 'GameFlag_Get(FLAG_BLEAK_KNOWN)' in f(BLEAK, 'Bleak_Gate') and '!GameFlag_Get(FLAG_WEIGH_LEDGER)' in f(INC, 'Weigh_TalkHarrow')
    order = ['FLAG_WEIGH_LEDGER);\n  }', 'FLAG_WEIGH_OPEN);\n    Actor', 'FLAG_WEIGH_FREED);\n  Event_SetExit']
    assert all('GameFlag_Set(' + o in INC for o in order)
    for m in set(re.findall(r'MsgWeigh\w+', INC + BLEAK)): assert f'msgctxt "{m}"' in PO, m
