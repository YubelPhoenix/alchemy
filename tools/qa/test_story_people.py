"""Heart, ???, the Wraith and Atropos have map sprites of their own, and nobody else wears them."""
from pathlib import Path
import re
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[2]/'games/tbs/src'; SC = R/'scene'
def sheet(n): return np.asarray(Image.open(R/f'graphics/sprite/spr_{n}.png')).reshape(-1, 32, 32)
def test_lady_mccoy_has_her_face_to_herself():
    assert [p.name for p in sorted(SC.glob('*')) if p.suffix in ('.c', '.inc') and 'SPRITE_WOMAN_WITH_PURPLE_HAIR' in p.read_text()] == ['mccoy_palace_grounds.c']
def test_heart_has_a_left_side():
    assert len(sheet(558)) == 48 and 'HEART_LEFT_SIDE_FRAMES + (u32)frame / 3 - 1' in (R/'field/field/sprite_draw.c').read_text()
def test_the_shape_is_her_shape():
    a, b = sheet(490), sheet(560)[:33]; assert set(np.unique(a)) == {0, 1} and ((a > 0) == (b > 0)).all()
def test_heart_and_she_are_seen_in_colour():
    # the author, 24 December 2026: "yes have them in color"
    for p in [*SC.glob('*.c'), *SC.glob('*.inc')]:
        t = p.read_text(); assert 'SPRITE_MYSTERY_LEADER,' not in t, p.name
        for l in t.split('\n'): assert not ('SPRITE_COLOR_BLACK' in l and ('HEART' in l or 'MYSTERY' in l)), (p.name, l)
def test_atropos_is_menardi_recoloured():
    assert ((sheet(561) > 0) == (sheet('033')[:33] > 0)).all() and 'SPRITE_MENARDI_ATROPOS, FLAG_DARK_ATROPOS_BEATEN' in (SC/'editor_exporttrial_tables.h').read_text()
def test_a_portrait_is_never_looked_for_in_an_empty_window():
    s = (SC.parent/'window/window/messages.c').read_text().split('static void Portrait_CloseResource(s32 resourceId) {', 1)[1].split('\n}', 1)[0]
    assert '#ifdef' not in s and s.index('if (portraitSprite == NULL)') < s.index('portraitSprite->kind')
