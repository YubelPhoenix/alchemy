"""The Djinn screens hold nine to a person, as the author asked on 24 December before any new Djinni is placed."""
from pathlib import Path
R = Path(__file__).resolve().parents[2]/'games/tbs'
def test_the_djinn_screen_drops_its_label_for_a_long_list():
    s = (R/'src/menu/menu/djinn.c').read_text()
    assert s.count('DjinnMenu_IsTall(') == 6 and 'DjinnMenu_IsTall(table) ? 12 : 10' in s and 'DJINN_CURSOR_WIDTH, 9, 6' in s
    assert '#define DJINN_LIST_ROWS 10 ' in (R/'include/djinn_menu.h').read_text()
def test_the_list_of_all_shows_nine_of_each():
    assert 'for (djinn = 0; djinn < 9; djinn++)' in (R/'src/menu/menu/status.c').read_text()
def test_the_eight_are_whole():
    """Each new Djinni: a name, words in the menu, numbers when set, a move with an effect, and a way to be shown."""
    import re
    po = (R/'text/en.po').read_text(); msg = lambda i: ''.join(re.findall(r'"([^"]*)"', re.search(r'msgid "%05d"\nmsgstr ((?:.*"\n)+)' % i, po)[1]))
    table = re.findall(r'    // (.*)\n    \{([^}]*)\}', (R/'src/game/djinn_table.c').read_text()); moves = (R/'src/game/abilities.c').read_text(); staging = (R/'src/battle/ability_staging.c').read_text()
    for n, name in ((7, 'Cairn'), (8, 'Root'), (27, 'Tide'), (28, 'Hoar'), (47, 'Slag'), (48, 'Wick'), (67, 'Hush'), (68, 'Umbra')):
        assert msg(1119+n) == name and 8 < len(msg(1638+n)) <= 38
        assert table[n][0] == name and f'.abilityId = {300+n}' in table[n][1] and '.hp = ' in table[n][1]
        assert re.search(r'    // %s\n    \{[^}]*\.effect = ABILITY_EFFECT_' % name, moves)
        assert len(re.findall(r', // %s\n' % name, staging)) == 2 and not re.search(r' 0, // %s\n' % name, staging)
def test_no_boss_falls_to_a_knockout_or_a_curse():
    s = (R/'src/game/game/battle_calc.c').read_text()
    assert '#define BOSS_HP_MIN 1500' in s and 'unit->hpMax >= BOSS_HP_MIN' in s
def test_cairn_comes_out_when_the_beast_is_beaten():
    s = (R/'src/scene/salt_vein.inc').read_text()
    assert 'GameFlag_Get(FLAG_SALT_WON) && !GameFlag_Get(FLAG_DJINNI(DJINNI_CAIRN))' in s and s.count('Salt_CairnComesOut();') == 2
def test_their_names_are_nobody_elses():
    """The author, 24 December, on Salt: "a name for a TLA djinn". Not one of The Lost Age's names or summons may come back."""
    import re
    tla = set(re.findall(r'"([A-Z][a-z]+)"', (R.parent/'tla/text/en.po').read_text()))
    assert not tla & {'Cairn', 'Root', 'Tide', 'Hoar', 'Slag', 'Wick', 'Hush', 'Umbra', 'Clinker', 'Singe', 'Smelt'}
