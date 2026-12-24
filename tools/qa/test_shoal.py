"""The Shoal-Market (scene/zealandia.c, map_factory/shoal.py and shoal_rooms.py): nobody stands on water or walks into a hut's side, every door leads in and
back out, everybody can be spoken to, and Alderwatch's gate sign gets home."""
import re
from pathlib import Path
from test_deepberth import reach, near
ROOT = Path(__file__).resolve().parents[2]; TBS = ROOT / 'games/tbs'; SRC = (TBS / 'src/scene/zealandia.c').read_text(); PO = (TBS / 'text/en.po').read_text()
grid = lambda n, w, h: [[int(c.split(':')[1], 16) for c in r.split()][:w] for r in (TBS / f'src/map/{n}/map.txt').read_text().split('\n')[1:h + 1]]
table = lambda name: re.search(r's%s\[\] = \{(.*?)SCENE_TABLE_END' % name, SRC, re.S)[1]
entrances = lambda k: {int(n): (int(x) // 16, int(z) // 16) for n, x, z in re.findall(r'IN\((\d+), (\d+), (\d+),', table(k + 'Entrances'))}
OUT, IN = grid('fab_shoal', 54, 44), grid('fab_shoal_rooms', 32, 32)
WHO = [(int(x) // 16, int(z) // 16) for x, z in re.findall(r'PERSON\(SPRITE_\w+, (\d+), (\d+),', table('ShoalActors'))]


def test_every_door_opens_from_the_south_only_and_leads_back():
    at, seen = entrances('Shoal'), reach(OUT, entrances('Shoal')[1], WHO)
    for n in range(2, 6):
        (x, z), = [(x, z) for z in range(44) for x in range(54) if OUT[z][x] == n]
        assert OUT[z][x - 1] == OUT[z][x + 1] == 255 and OUT[z + 1][x] == 0 and at[n] == (x, z + 1) and (x, z) in seen, n


def test_each_hut_is_entered_on_its_floor():
    for n, p in entrances('Hut').items():
        seen = reach(IN, p); assert IN[p[1]][p[0]] == 0 and {IN[z][x] for x, z in seen} == {0, n}, n


def test_all_ground_is_reached_and_everybody_can_be_spoken_to():
    g = [[v for v in r] for r in OUT]; assert reach(g, (27, 2)) == {(x, z) for z in range(44) for x in range(54) if g[z][x] < 40}
    seen = reach(OUT, (27, 2), WHO); assert len(WHO) == 6 and all(OUT[z][x] == 0 and near((x, z), seen) for x, z in WHO)
    for k in (40, 41, 42, 43): assert any(near((x, z), seen) for z in range(44) for x in range(54) if OUT[z][x] == k), k


def test_the_sign_goes_home_and_the_older_gift_is_still_reached():
    a = (TBS / 'src/scene/alderwatch_services.inc').read_text(); t = (TBS / 'src/scene/alderwatch_scene_tables.inc').read_text()
    assert 'GameFlag_Set(FLAG_SHOAL_SIGN_CARRIED)' in SRC and 'GameFlag_Clear(FLAG_SHOAL_SIGN_CARRIED)' in a and 'GameFlag_Set(FLAG_ALDERWATCH_SIGN_HUNG)' in a and 'Alderwatch_TalkGateWatch(actor)' in a
    assert t.index('Alderwatch_BringSign') < t.index('Alderwatch_TalkSignWatch') < t.index('EVENT(Alderwatch_TalkGateWatch)')


def test_nobody_is_walked_away_to_be_hidden():
    for f in ('zealandia.c', 'alderwatch.c', 'alderwatch_services.inc'): assert 'Actor_SetPositionAndReset' not in (TBS / 'src/scene' / f).read_text(), f      # that one walks


def test_every_line_is_written_and_every_flag_is_known():
    flags = (TBS / 'include/flags.h').read_text()
    for m in set(re.findall(r'\bMsgShoal\w+', SRC)): assert f'msgctxt "{m}"' in PO, m
    for f in set(re.findall(r'\bFLAG_SHOAL_\w+', SRC)): assert f'#define {f} ' in flags, f


def test_it_stands_on_nereths_map():
    lw = (TBS / 'src/scene/lower_world.c').read_text(); assert 'SCENE_EXIT(LOWER_SHOAL_MARKET + 1, ShoalMarket, 1)' in lw and 'DOOR(LOWER_SHOAL_MARKET)' in lw and 'LOWER_WORLD_FROM(LOWER_SHOAL_MARKET)' in SRC
