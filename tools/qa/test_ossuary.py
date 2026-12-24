"""The Ossuary (ossuary.inc, map_factory/ossuary.py): three floors and the vault, as the installed map and the scene's own tables have them."""
import re
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; TBS = ROOT / 'games/tbs'; SRC = (TBS / 'src/scene/ossuary.inc').read_text(); TEXT = (TBS / 'text/en.po').read_text()
G = [[int(c.split(':')[1], 16) for c in r.split()] for r in (TBS / 'src/map/fab_ossuary/map.txt').read_text().split('\n')[1:] if r]
GRAVES = [(int(x), int(z), int(f), m, l, t) for x, z, f, m, l, t in re.findall(r'\{(\d+), (\d+), (\d), (FLAG_\w+), (\w+), MSGNO\((\w+)\)\}', SRC)]
DOORS = [(int(x), int(z), f) for x, z, f in re.findall(r'\{(\d+), (\d+), (FLAG_OSSUARY_\w+_DOOR)\}', SRC)]
IN = [(16, 27), (50, 27), (16, 56), (49, 56)]             # where each floor is come into from the one above it
say = lambda n: ' '.join(re.search(r'msgctxt "%s"\nmsgid "\d+"\nmsgstr ((?:"[^\n]*"\n?)+)' % n, TEXT)[1].replace('\\n', ' ').replace('"\n"', '').strip('"\n').split())


def reach(start):
    seen, q = {start}, deque([start])
    while q:
        x, z = q.popleft()
        for n in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
            if n not in seen and 0 <= n[0] < 64 and 0 <= n[1] < 62 and G[n[1]][n[0]] < 40: seen.add(n); q.append(n)
    return seen


FLOORS = [reach(p) for p in IN]


def test_floors_are_apart_and_nothing_bare_is_out_of_reach():
    assert all(not a & b for i, a in enumerate(FLOORS) for b in FLOORS[i + 1:])
    assert {(x, z) for z in range(62) for x in range(64) if G[z][x] < 40} == set().union(*FLOORS)


def test_each_door_is_shut_seen_from_its_floor_and_leads_on():
    for k, (x, z, f) in enumerate(DOORS):
        assert G[z + 1][x] in (44, 52, 57) and G[z][x] == 255 and (x, z + 2) in FLOORS[k]
        assert G[63][64 + k * 2] == (3, 5, 1)[k]          # the way on, once it is open
    assert 'SCENE_EXIT(3, OssuaryGallery, 3)' in SRC and 'SCENE_EXIT(5, OssuaryGallery, 5)' in SRC and 'SCENE_EXIT(1, OssuaryVault, 1)' in SRC


def test_the_way_back_is_always_open():
    out = {0: 2, 1: 4, 2: 6, 3: 1}
    for k, e in out.items(): assert any(G[z][x] == e for x, z in FLOORS[k])


def test_every_grave_can_be_read_and_revealed():
    assert len(GRAVES) == 13 and len({g[3] for g in GRAVES}) == 13
    for x, z, f, *_ in GRAVES:
        assert {G[z + j][x + i] for i in (0, 1) for j in range(3)} <= set(range(40, 60)) and any((x + i, z + 3) in FLOORS[f] for i in (0, 1))



def test_each_door_has_its_grave_on_its_own_floor_and_the_texts_say_so():
    locks = {l: (f, t) for _, _, f, _, l, t in GRAVES if l != 'OSS_NO_LOCK'}
    assert {l: f for l, (f, _) in locks.items()} == {'FLAG_OSSUARY_FIRST_DOOR': 0, 'FLAG_OSSUARY_LOCK_ARCH': 1, 'FLAG_OSSUARY_LOCK_CIRCLE': 1, 'FLAG_OSSUARY_THIRD_DOOR': 2}
    mark = lambda l: re.search(r'family mark: (.*?)\.', say(locks[l][1]))[1]
    assert mark('FLAG_OSSUARY_FIRST_DOOR') in say('MsgOssDoorFirst').lower()
    assert mark('FLAG_OSSUARY_LOCK_ARCH') in say('MsgOssDoorSecond').lower() and mark('FLAG_OSSUARY_LOCK_CIRCLE') in say('MsgOssDoorSecond').lower()
    assert 'no mark' in say('MsgOssDoorThird') and 'No mark' in say(locks['FLAG_OSSUARY_THIRD_DOOR'][1])
    assert len({say(g[5]) for g in GRAVES}) == 13                          # no two families share a mark


def test_a_mark_is_never_pressed_blind_and_a_done_stone_never_wakes_anything():
    body = SRC.split('static void Ossuary_Grave(void) {')[1].split('\n}\n')[0]
    assert body.index('!GameFlag_Get(grave->mark)') < body.index('MsgOssPress') and '!(grave->lock && GameFlag_Get(grave->lock))' in body


def test_old_saves_keep_the_vault():
    arrive = SRC.split('static void Ossuary_Arrive(void) {')[1].split('\n}\n')[0]
    for f in ('FLAG_OSSUARY_REGISTER_READ', 'FLAG_OSSUARY_GUARDIAN_CLEARED', 'FLAG_OSSUARY_OFFERING_TAKEN'): assert f in arrive
    for n, x, z in re.findall(r'\{(\d), CONDITION_ALWAYS, (\d+), 0, (\d+), FACING', SRC): assert any((int(x) // 16, int(z) // 16) in f for f in FLOORS), (n, x, z)
    assert (264 // 16, 440 // 16) in FLOORS[0] and (792 // 16, 904 // 16) in FLOORS[3]


def test_the_count_goes_up_on_the_way_down():
    order = [say(n) for n in ('MsgOssCountFirst', 'MsgOssCountSecond', 'MsgOssCountThird', 'MsgWeyardOssuaryCounting')]
    assert [o.split('.')[0].split('{')[0] for o in order] == ['Forty', 'Seventy six', 'One hundred and nine', 'One hundred and twelve']
