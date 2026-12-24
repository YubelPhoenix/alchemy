"""The Silent Threshold: the tide puzzle opens one way at a time and never shuts anybody in; the scene, the fight and the square follow in order."""
import re
from collections import deque
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; S = ROOT/'games/tbs/src'; INC = (S/'scene/threshold.inc').read_text(); BLEAK = (S/'scene/bleakwatch.inc').read_text(); PO = (ROOT/'games/tbs/text/en.po').read_text()
RAW = [r.split() for r in (S/'map/fab_silent_threshold/map.txt').read_text().split('\n')[1:] if r]
def part(x0, z0, w=28, h=60): return [[int(c.split(':')[1], 16) for c in r[x0:x0+w]] for r in RAW[z0:z0+h]]
HIGH, LOW, KEPT, TRACK = part(0, 0), part(32, 0), part(64, 60), part(0, 60)
def reach(g, a, shut=()):
    seen, q = {a}, deque([a])
    while q:
        x, z = q.popleft()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if 0 <= c[1] < len(g) and 0 <= c[0] < len(g[0]) and c not in seen and c not in shut and g[c[1]][c[0]] < 40: seen.add(c); q.append(c)
    return seen
IN, MOUTH, LOWER, UPPER, LOWER_PLATE, UPPER_PLATE = (13, 58), (20, 5), (8, 50), (5, 19), (8, 47), (5, 27)

def drift():
    g = [r[:] for r in HIGH]
    for z in range(6):
        for x in range(3): g[40+z][12+x] = part(60, 40, 3, 6)[z][x]
    return g

def test_first_the_tide_goes_out():
    assert HIGH == KEPT                                               # what the scene copies back is what was there
    dry = reach(HIGH, IN, {LOWER})
    assert (LOWER[0], LOWER[1]+1) in dry and MOUTH not in dry and not any(z < 40 for _, z in dry)
    out = reach(LOW, IN, {LOWER_PLATE, UPPER})
    assert (UPPER[0], UPPER[1]-1) in out and MOUTH not in out and (20, 49) in out      # the crate stands on the sea bed

def test_then_it_comes_back_and_nobody_is_shut_in():
    back = reach(drift(), (UPPER_PLATE[0], UPPER_PLATE[1]-1), {LOWER_PLATE, UPPER_PLATE})
    assert {MOUTH, IN} <= back
    assert IN in reach(LOW, (5, 18), {LOWER_PLATE, UPPER})            # and leaving half way is always possible

def test_stones_have_their_tracks():
    open_ = {(x, z) for z in range(60) for x in range(28) if TRACK[z][x] == 0}
    assert open_ == {(8, z) for z in range(47, 52)} | {(5, z) for z in range(17, 28)}
    assert f'PIXELS({LOWER[0]} * 16 + 8), 0, PIXELS({LOWER[1]} * 16 + 8)' in INC and f'PIXELS({UPPER[0]} * 16 + 8), 0, PIXELS({UPPER[1]} * 16 + 8)' in INC
    assert 'lower->z.fixed >> 20 == 47' in INC and 'upper->z.fixed >> 20 == 27' in INC

def test_the_sand_can_be_walked():
    g = [[int(c.split(':')[1], 16) for c in r.split()[:40]] for r in (S/'map/fab_threshold_stones/map.txt').read_text().split('\n')[1:43]]
    seen = reach(g, (19, 39)); rows = re.search(r'sThreshStonesActors\[\] = \{(.*?)\n\};', INC, re.S)[1]
    who = [(int(x)//16, int(z)//16) for x, z in re.findall(r'SPRITE_\w+, (\d+), (\d+)', rows)]
    assert len(who) == 7 and all(w in seen for w in who) and any(g[z][x] == 1 for x, z in seen)

def test_the_story_goes_in_order():
    f = lambda t, name: t[t.index(f'static void {name}(void) {{'):].split('\n}\n')[0]
    assert 'GameFlag_Get(FLAG_WEIGH_FREED) && !GameFlag_Get(FLAG_THRESH_FOLLOWED)' in INC and 'GameFlag_Set(FLAG_THRESH_AWAY)' in f(INC, 'Thresh_Follow')
    won, told = f(INC, 'Thresh_Won'), f(BLEAK, 'Bleak_ReadAloud')
    assert 'GameFlag_Set(FLAG_BLEAK_GATHERED)' in won and 'gSaveBlock.sequenceResult != 3' in INC
    assert all(s in told for s in ('GameFlag_Clear(FLAG_BLEAK_GATHERED)', 'GameFlag_Clear(FLAG_THRESH_AWAY)', 'GameFlag_Set(FLAG_BLEAK_TOLD)'))
    assert 'THRESH_ATROPOS,' not in won                                # she is seen, not fought
    for m in set(re.findall(r'Msg(?:Thresh|Square|After)\w+', INC+BLEAK)): assert f'msgctxt "{m}"' in PO, m
