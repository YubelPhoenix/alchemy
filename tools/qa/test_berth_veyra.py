"""Veyra at Deep Berth and the three soldiers of the king's (docs/nereth-places-and-story.md, "Maelis and Veyra"; approved 25 December 2026)."""
import re
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'games/tbs/src'
SCENE = (SRC / 'scene/berth_veyra.inc').read_text()
PO = (ROOT / 'games/tbs/text/en.po').read_text()


def said(name):
    m = re.search(rf'msgctxt "{name}"\nmsgid "\d+"\nmsgstr (.*?)(?:\n\n|$)', PO, re.S)
    text = ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', m[1]))
    return ' '.join(re.sub(r'\{\w+\}|\\n', ' ', text).split())


def test_the_lines_are_the_approved_ones():
    assert [said(n) for n in ('MsgBerthSoldierWhere', 'MsgBerthVeyraNo', 'MsgBerthIsaacLeave', 'MsgBerthGaretDoor', 'MsgBerthVeyraDoor', 'MsgBerthMiaFriend', 'MsgBerthVeyraWhy')] == [
        'The king wants the steward dead. Where is she?', "I don't know. I wouldn't tell you.", 'Leave her alone.', 'I thought you were staying at that door.',
        "There's nothing behind it now. I'm looking for Maelis.", 'Is she your friend?', 'She was. I want to hear why she did it.']


def test_it_waits_for_what_it_speaks_of():
    """she must have stood at the door, the steward's letter been read, and the Lockworks be done"""
    rule = SCENE[SCENE.index('Berth_VeyraIsCornered'):SCENE.index('Berth_VeyraByTheShip')]
    assert all(f in rule for f in ('FLAG_LOCK_DROWNED', 'FLAG_VEYRA_WON', 'FLAG_OFFICE_LETTER', '!GameFlag_Get(FLAG_BERTH_VEYRA_MET)'))


def test_she_is_not_in_two_places_and_her_ring_is_not_lost():
    street = (SRC / 'field/story_scenes.c').read_text(); enter = street[street.index('void Veyra_Enter(void)'):street.index('void Veyra_Talk(void)')]
    assert enter.index('FLAG_BERTH_VEYRA_MET') < enter.index('Story_Place(Y, VEYRA_GUARDS_X')
    assert SCENE.count('Berth_GiveRing()') == 2


def test_everyone_stands_on_open_ground():
    rows = [[int(c.split(':')[1], 16) for c in r.split()] for r in (SRC / 'map/fab_deepberth/map.txt').read_text().split('\n')[1:] if ':' in r]
    spots = [(392, 392), (264, 376), (456, 392), (480, 392), (424, 392)] + [tuple(map(int, p)) for p in re.findall(r'\{(\d+), (\d+)\}', SCENE)]
    assert len(spots) == 11 and not [(x, z) for x, z in spots if rows[z // 16][x // 16] == 255]


def test_the_soldier_is_whole():
    im = np.array(Image.open(SRC / 'graphics/monster/kings_soldier.png')); assert im.shape == (768, 64) and all((im[k * 64:k * 64 + 64] > 0).sum() > 500 for k in range(12))
    old = np.array(Image.open(ROOT / 'games/tla/src/graphics/monster/red_warrior.png')); assert ((im > 0) == (old > 0)).all()      # every pose is the Lost Age's own; only the colours are new
    assert '#define FORMATION_COUNT (FORMATION_KINGS_SOLDIERS + 1)' in (SRC / 'battle/battle/formation.c').read_text()
    assert (SRC / 'window/window/decode.c').read_text().count('argument >= ABILITY_SOLDIER_SURROUND') == 2
    ids = (ROOT / 'games/tbs/include/ability_ids.h').read_text(); assert 'SOLDIER_SURROUND = 0x25a' in ids and 'SOLDIER_KINGS_ORDER = 0x25b' in ids and 'ABILITY_LAST = ABILITY_SOLDIER_KINGS_ORDER' in ids
    stage = [l.split('// ')[1].strip() for l in (SRC / 'battle/ability_staging.c').read_text().splitlines() if '// ' in l and 'ANIM' in l]; assert stage[-2:] == ['Surround', "King's Order"] == [said('MsgSoldierSurround'), said('MsgSoldierKingsOrder')]
