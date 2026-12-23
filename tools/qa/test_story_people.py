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
    assert len(sheet(558)) == 44 and 'HEART_LEFT_SIDE_FRAMES + (u32)frame / 3 - 1' in (R/'field/field/sprite_draw.c').read_text()
def test_the_shape_is_her_shape():
    a, b = sheet(490), sheet(560); assert set(np.unique(a)) == {0, 1} and ((a > 0) == (b > 0)).all()
def test_she_is_seen_only_at_the_crack():
    assert [p.name for p in sorted(SC.glob('*.c')) if 'SPRITE_MYSTERY_SEEN' in p.read_text()] == ['tunnel_ruins.c']
def test_atropos_is_menardi_recoloured():
    assert ((sheet(561) > 0) == (sheet('033')[:33] > 0)).all() and 'SPRITE_MENARDI_ATROPOS, FLAG_DARK_ATROPOS_BEATEN' in (SC/'editor_exporttrial_tables.h').read_text()
