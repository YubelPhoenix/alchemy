"""The Wraith in Mournhollow after the Rift (docs/ashfall-returning-rift-figures.md; approved 25 December 2026)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'games/tbs/src'
SCENE = (SRC / 'field/story_mournhollow.inc').read_text()
PO = (ROOT / 'games/tbs/text/en.po').read_text()


def said(name):
    m = re.search(rf'msgctxt "{name}"\nmsgid "\d+"\nmsgstr (.*?)(?:\n\n|$)', PO, re.S)
    return ' '.join(re.sub(r'\{\w+\}|\\n', ' ', ''.join(re.findall(r'"((?:[^"\\]|\\.)*)"', m[1]))).split())


def test_the_lines_are_the_approved_ones_in_their_order():
    assert [(m[1], said(m[2])) for m in re.finditer(r'Story_S(?:peak|ay)\((\w), (?:\w, )?(MsgMourn\w+)', SCENE)] == [
        ('V', "You're alive."), ('W', 'I thought I was dead, too.'), ('V', 'Are you hurt?'), ('W', "Don't ask me that. Not you."), ('I', 'Do you have anywhere to go?'), ('W', 'No.'), ('M', 'You could come with us.'),
        ('W', 'With him? No.'), ('V', "I know you're my daughter. What did I do to you?"), ('W', "I don't want to talk about it."), ('V', 'Can you at least tell me your name?'), ('G', 'At least she talked to us this time.'), ('V', 'Her hands were shaking.')]


def test_only_after_the_rift_and_the_gate_and_only_once():
    enter = SCENE[SCENE.index('void Mourn_Enter'):SCENE.index('void Mourn_Talk')]
    assert 'FLAG_DARK_RIFT_KARIS_BEATEN' in enter and 'FLAG_NERETH_GATE_TOLD' in enter and 'GameFlag_SetFar(FLAG_MOURN_WRAITH_MET)' in SCENE
    assert 'SPRITE_WRAITH_UNHOODED,FLAG_MOURN_WRAITH_MET' in (SRC / 'scene/gaol.c').read_text()      # her hood stays down


def test_everyone_stands_on_open_ground():
    rows = [[int(c.split(':')[1], 16) for c in r.split()] for r in (SRC / 'map/map_editor_mournhollow/map.txt').read_text().split('\n')[1:]]
    spots = [tuple(map(int, p)) for p in re.findall(r'\{(\d+), (\d+)\}', SCENE)] + [tuple(map(int, p)) for p in re.findall(r'Story_Walk\(\w, (\d+), (\d+)\)', SCENE)]
    assert len(spots) == 11 and not [(x, z) for x, z in spots if rows[z // 16][x // 16] == 255]


def test_her_steps_are_drawn():
    assert (SRC / 'graphics/sprite/spr_596.tsv').read_text().splitlines()[2] == 'anim\tframe 30 7, frame 15 7, frame 18 7, frame 21 7, frame 24 7, frame 27 7, loop'
