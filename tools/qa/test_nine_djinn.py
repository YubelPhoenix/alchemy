"""The Djinn screens hold nine to a person, as the author asked on 24 December before any new Djinni is placed."""
from pathlib import Path
R = Path(__file__).resolve().parents[2]/'games/tbs'
def test_the_djinn_screen_drops_its_label_for_a_long_list():
    s = (R/'src/menu/menu/djinn.c').read_text()
    assert s.count('DjinnMenu_IsTall(') == 6 and 'DjinnMenu_IsTall(table) ? 12 : 10' in s and 'DJINN_CURSOR_WIDTH, 9, 6' in s
    assert '#define DJINN_LIST_ROWS 10 ' in (R/'include/djinn_menu.h').read_text()
def test_the_list_of_all_shows_nine_of_each():
    assert 'for (djinn = 0; djinn < 9; djinn++)' in (R/'src/menu/menu/status.c').read_text()
