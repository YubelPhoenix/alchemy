"""Vaelen and Maelis, first seen: once, on the way out of Bleakwatch, with nobody named and nothing given away."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; S = ROOT/'games/tbs/src'
INC, BLEAK, PO = (S/'scene/laid_table.inc').read_text(), (S/'scene/bleakwatch.inc').read_text(), (ROOT/'games/tbs/text/en.po').read_text()
def said(): return {m: re.sub(r'\{\w+\}|\\n|"|\n', ' ', re.search(rf'msgctxt "{m}"\nmsgid "\d+"\nmsgstr (.*?)\n(?:\n|$)', PO+'\n', re.S)[1]) for m in re.findall(r'Msg(?:Laid)\w+', INC)}

def test_it_plays_once_and_the_road_is_open_afterwards():
    assert BLEAK.index('GameFlag_Set(FLAG_LAID_TABLE_DUE)') > BLEAK.index('static void Bleak_ReadAloud')
    assert '{TRIGGER_EXIT, 1, FLAG_LAID_TABLE_DUE, 1}, {TRIGGER_EXIT, 1, IF_FLAG_SET(FLAG_LAID_TABLE_DUE), 8}' in BLEAK
    end = INC[INC.index('GameFlag_Clear(FLAG_LAID_TABLE_DUE)'):]
    assert 'Event_SetExitRequest(1)' in end and 'LOWER_WORLD_FROM(LOWER_BLEAKWATCH)' in end

def test_nobody_is_named_and_the_king_is_left_for_namaris():
    lines = said(); assert len(lines) == 19
    for t in lines.values(): assert not re.search(r'Vaelen|Maelis|Namaris|Varethia|king|steward|Veyra', t), t

def test_every_step_is_on_open_floor():
    g = [[int(c.split(':')[1], 16) for c in r.split()[:18]] for r in (S/'map/fab_laid_table/map.txt').read_text().split('\n')[1:18]]
    stops = [(152, 10)]+[(int(x), int(z)) for x, z in re.findall(r'Laid_Walk\((\d+), (\d+)\)', INC.replace('LAID_NEXT_SEAT, 105', '208, 105'))]
    for (a, b), (c, d) in zip(stops, stops[1:]):
        assert a == c or b == d                                        # square to the room, so nothing is cut across
        for x in range(min(a, c), max(a, c)+1, 4):
            for z in range(min(b, d), max(b, d)+1, 4): assert g[z//16][x//16] < 40, (x, z)

def test_table_and_chairs_are_solid_and_the_floor_between_them_is_not():
    g = [[int(c.split(':')[1], 16) for c in r.split()[:18]] for r in (S/'map/fab_laid_table/map.txt').read_text().split('\n')[1:18]]
    assert all(g[z][x] == 255 for z in (7, 8) for x in range(4, 14))
    for m in (96, 144, 192): assert all(g[z][(m+d)//16] == 255 for z in (5, 6, 9) for d in (-11, 10))
    assert all(g[z][x] == 0 for z in (5, 6) for x in (2, 3, 7, 10, 13, 14, 15))

def test_they_sit_behind_the_table_and_before_their_chairs():
    assert 'Actor_SetSpritePriority(actor, LAID_BEHIND_TABLE)' in INC and 'Actor_SetSpritePriority(ACTOR_PARTY_LEADER, LAID_BEHIND_TABLE)' in INC
    head = re.search(r'map_header ([^\n]+)', (S/'map/fab_laid_table/map.s').read_text())[1].split(', ')
    assert head[4] == '3' and head[6] == '2'                           # the far chairs' layer lies under a seated sprite, the table's over it

def test_only_their_eyes_move_when_they_stand():
    import numpy as np
    from PIL import Image
    for n in (590, 591):
        F = np.asarray(Image.open(S/f'graphics/sprite/spr_{n}.png')).reshape(33, 32, 32)
        for f in (3, 6, 9, 12):
            z, x = np.nonzero(F[f] != F[0])
            assert len(z) <= 12 and (not len(z) or z.max()-z.min() <= 3 and x.max()-x.min() <= 6), (n, f, len(z))
        heads = {F[f][np.nonzero(F[f].any(1))[0][0]:][:12].tobytes() for f in range(15, 31, 3)}
        assert len(heads) == 1, n                                      # and the head is one head while they walk
