import copy
import json
from pathlib import Path

import pytest

import native_continuity as nc

CASES = json.loads((Path(__file__).resolve().parent / 'examples' / 'native_continuity_cases.json').read_text())


def kinds(samples, name, **kw):
    return [p['kind'] for p in nc.review(samples, list(samples[0]['actors']), **kw)['actors'][name]['problems']]


# Real frames of the game.
@pytest.mark.parametrize('case,name,kind', [
    ('miller_teleport', 'MILLER', 'teleport'), ('prisoner_teleport', 'PRISONER', 'teleport'),
    ('prisoner_vanishes', 'PRISONER', 'disappears'), ('ledge', 'MILLER', 'height jump'),
    ('stalled', 'MILLER', 'has a target and does not move')])
def test_defects_seen_in_the_game(case, name, kind):
    assert kinds(CASES[case], name) == [kind]


def test_a_routed_corner_is_clean():
    assert kinds(CASES['routed_corner'], 'PRISONER') == []


def walk(n=40, speed=2.0):
    """An event that walks one actor across the view: idle, event, idle."""
    out = []
    for f in range(n):
        x = 100 + speed * min(max(f - 5, 0), n - 10)
        moving = 5 < f <= n - 5
        out.append(dict(frame=f, camera_xyz=[120, 0, 100], camera_limit=4.0, event_running=2 <= f < n - 2, actors={'A': dict(
            xyz=[x, 0, 100], kind=1, velocity=[speed * moving, 0, 0], speed_limit=speed, target=None, paused=0,
            sprite_rect=[int(x) - 8, 70, int(x) + 8, 102], animation=dict(number=2 if moving else 1))}))
    return out


def test_whole_event_is_continuous():
    assert nc.review(walk(), ['A'])['status'] == 'continuous'


def test_sparse_or_partial_capture_proves_nothing():
    s = walk()
    assert nc.review(s[::4], ['A'])['status'] == 'unresolved'
    assert nc.review(s[5:], ['A'])['status'] == 'unresolved'
    assert nc.review(s[:-5], ['A'])['status'] == 'unresolved'
    assert nc.review([dict(x, event_running=False) for x in s], ['A'])['status'] == 'unresolved'


@pytest.mark.parametrize('at', [3, 20, 36])
def test_a_jump_is_found_between_walks_as_well_as_in_them(at):
    s = walk()
    for x in s[at:]:
        x['actors']['A']['xyz'][2] += 12
    assert 'teleport' in kinds(s, 'A')


def test_two_pixel_average_cannot_hide_a_jump():
    s = walk()
    s[20]['actors']['A']['xyz'][0] += 9            # there and back: the ends and the mean are right
    assert kinds(s, 'A').count('teleport') == 2


def test_sprite_jump_without_actor_movement():
    s = walk()
    for x in s[37:]:
        x['actors']['A']['sprite_rect'] = [v + 12 for v in x['actors']['A']['sprite_rect']]
    assert kinds(s, 'A') == ['sprite jump']


def test_sliding_and_marking_time():
    s = walk()
    for x in s:
        x['actors']['A']['animation'] = dict(number=1)
    assert 'slides without stepping' in kinds(s, 'A')
    s = walk(speed=0.0)
    for x in s:
        x['actors']['A']['animation'] = dict(number=2)
    assert kinds(s, 'A') == ['steps without moving']


def test_camera_cut_and_declared_cut():
    s = walk()
    for x in s[20:]:
        x['camera_xyz'] = [160, 0, 100]
    assert 'camera cut' in [p['kind'] for p in nc.review(s, ['A'])['actors']['camera']['problems']]
    cut = dict(actor='camera', first=20, last=20, reason='a cut to the gate')
    r = nc.review(s, ['A'], [cut])
    assert r['actors']['camera']['problems'] == [] and r['actors']['camera']['notes']
    assert nc.cut_problems([cut], ['A']) == []
    assert nc.cut_problems([dict(cut, reason=' ')], ['A']) and nc.cut_problems([dict(cut, actor='B')], ['A'])


def test_moves_out_of_view_are_noted_not_rejected():
    s = walk()
    for x in s:
        x['actors']['A']['xyz'][2] += 900
    for x in s[20:]:
        x['actors']['A']['xyz'][0] += 300
    r = nc.review(s, ['A'])
    assert r['status'] == 'continuous' and r['actors']['A']['notes']


def test_review_does_not_change_its_samples():
    s = walk(); before = copy.deepcopy(s); nc.review(s, ['A']); assert s == before
