import struct
import tempfile
from pathlib import Path
from unittest.mock import patch, Mock
import pytest
from tactical_probe import decode_menu, committed, select, fight, cure_or_attack


def work(actor, icons, ability=0):
    b = bytearray(0x104)
    b[0x24:0x27] = bytes(icons)
    struct.pack_into('<i', b, 0xe0, actor)
    struct.pack_into('<H', b, 0x96, ability)
    return b


@pytest.mark.parametrize('actor,icons,phase', [(-1,(0,0,0),'party'), (0,(0,0,1),'member'),
    (2,(1,0,1),'submenu'), (2,(1,1,1),'submenu'), (3,(0,1,1),'initializing'),
    (99,(0,0,1),'initializing'), (1,(0,2,1),'initializing')])
def test_menu_phases(actor, icons, phase):
    m = decode_menu(work(actor, icons, 69))
    assert m['phase'] == phase
    if phase == 'submenu': assert m['abilities'][0] == 69


def action(u,k,p=0): return dict(unit=u,kind=k,parameter=p,target=384,range=1)


def test_readback_distinguishes_actor_and_ability():
    previous = [action(0,0),action(1,1,69)]
    assert not committed(previous, previous, 1, 1, 69)
    assert not committed(previous, previous+[action(2,1,70)], 2, 1, 69)
    assert not committed(previous, previous+[action(3,1,69)], 2, 1, 69)
    assert committed(previous, previous+[action(2,1,69)], 2, 1, 69)
    assert committed(previous, previous+[action(0,0)], 0, 0)


def test_target_confirmation_stops_before_next_member():
    s=Mock(); reader=Mock(); before=[]; after=[action(0,0)]
    menus=[{'phase':'member','actor':0},{'phase':'submenu','actor':0},{'phase':'member','actor':1}]
    with tempfile.TemporaryDirectory() as d, patch('tactical_probe.menu', side_effect=menus), patch('tactical_probe.actions', side_effect=[before,before,after,after]):
        r=select(s, reader, 'attack', Path(d), 0)
    assert r['queued'] and r['unit']==0
    assert s.press.call_count==2


def test_wrong_actor_never_blind_confirms():
    s=Mock();reader=Mock()
    with tempfile.TemporaryDirectory() as d, patch('tactical_probe.menu', side_effect=[{'phase':'member','actor':0},{'phase':'member','actor':1}]), patch('tactical_probe.actions', return_value=[]):
        with pytest.raises(RuntimeError, match='command not confirmed'):
            select(s,reader,'attack',Path(d),0)
    assert s.press.call_count==1


def test_requires_explicit_plan():
    with pytest.raises(ValueError):
        fight(Mock(),Mock(),Path('.'),plan=None)


def test_cure_policy_targets_living_wounded_member_and_respects_pp():
    party = [dict(unit=0, hp=118, hp_max=118, pp=30),
             dict(unit=1, hp=50, hp_max=101, pp=30)]
    assert cure_or_attack({'party': party}, 0) == 'cure:1'
    party[0]['hp'] = 35
    assert cure_or_attack({'party': party}, 0) == 'cure:0'
    party[0]['pp'] = 2
    assert cure_or_attack({'party': party}, 0) == 'attack'
    party[0]['hp'], party[0]['pp'], party[1]['hp'] = 118, 30, 0
    assert cure_or_attack({'party': party}, 0) == 'attack'


def test_paged_psynergy_cursor_readback():
    raw = work(0, (1, 0, 1))
    struct.pack_into('<ii', raw, 0x30, 2, 5)
    struct.pack_into('<H', raw, 0x96 + 7 * 2, 90)
    state = decode_menu(raw)
    assert state['row'] + state['page'] == 7
    assert state['abilities'][7] == 90
