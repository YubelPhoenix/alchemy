"""The Last Quays' nine people: the author's lines word for word, faces of their own, standing on open floor."""
import hashlib, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
S = ROOT/'games/tbs/src'
C = (S/'scene/drowned_reach.c').read_text()
R = (S/'field/story_reach.inc').read_text()


def cells(name):
    rows = (S/f'map/{name}/map.txt').read_text().split('\n')[1:]
    return [[int(c.split(':')[1], 16) for c in r.split()] for r in rows if ':' in r]


def test_cassian_says_what_was_approved_in_order():
    order = ['MsgQuayCassianRoom', 'MsgQuayIsaacChoose', 'MsgQuayCassianBowl', 'MsgQuayMiaBack', 'MsgQuayCassianAsked']
    told = R[R.index('Story_Walk(I, 136'):]
    assert re.findall(r'MsgQuay\w+', told) == order
    text = (ROOT/'games/tbs/text/en.po').read_text()
    for line in ("I still make her bed.", "How did you choose?", "You could have put it"):
        assert line in text


def test_everybody_stands_on_open_floor():
    for table, name in (('sQuayActors', 'fab_last_quays'), ('sHouseActors', 'fab_quays_rooms')):
        grid = cells(name)
        spots = re.findall(r'\(SPRITE_\w+, (\d+), (\d+),', C.split(table+'[] = {')[1].split('};')[0])
        assert len(spots) == (3 if name == 'fab_last_quays' else 6)
        for x, z in spots:
            assert grid[int(z)//16][int(x)//16] & 0xff == 0, (name, x, z)


def test_nine_faces_nobody_else_has():
    d = S/'graphics/sprite'
    own = {hashlib.md5((d/f'spr_{n}.png').read_bytes()).digest() for n in range(654, 663)}
    rest = {hashlib.md5(p.read_bytes()).digest() for p in d.glob('spr_*.png') if p.stem not in {f'spr_{n}' for n in range(654, 663)}}
    assert len(own) == 9 and not own & rest
