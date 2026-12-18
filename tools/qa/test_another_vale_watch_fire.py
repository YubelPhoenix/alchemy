"""Generated native cinematic fire and finite voice glyph patches."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit'))
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'))
from atmosphere import cinematic_fire
import film_dialogue


def test_source_bound_fire_and_reserved_obj_budget():
    text,report=cinematic_fire.generate()
    assert cinematic_fire.OUT.read_text()==text
    assert report['frames']==5 and report['frames_per_pose']==4
    assert report['tiles']==[128,147] and report['max_objects']<128
    source=(ROOT/'games/tbs/src/field/another_vale_film.c').read_text()
    assert 'Film_WatchFire(f, motionFrame, scroll, out,' in source
    assert 'Film_HouseCooling(frame, a[2], out) >= 28' in source
    assert 'WATCH_FIRE_TILE + pose * 4' in source
    assert 's32 scroll = -4 - (76 * tilt >> 8)' in source
    assert 'Film_RoofSparks(motionFrame, centre, scroll, out)' in source
    assert 'gBgScroll[0].y = scroll;' in source


def test_glyph_patches_stay_inside_actual_window_vram():
    font=film_dialogue.native_font()
    for name,lines in film_dialogue.pages():
        tiles,tilemap,patches,glyphs=film_dialogue.render(lines,font)
        assert len(tiles)<=80*32 and len(tilemap)==2048
        assert all(slot < len(tiles)//32 and len(tile)==32 for slot,tile in patches)
        assert len(glyphs)==sum(map(len,lines))+1
        assert glyphs[-1][-1]==0


def test_dialogue_window_mask_matches_generated_frame_tiles():
    import struct
    font = film_dialogue.native_font()
    generated = film_dialogue.generate()
    for name, lines in film_dialogue.pages():
        tiles, tilemap, patches, _ = film_dialogue.render(lines, font)
        left, top, width, height = film_dialogue.window_bounds(lines, font[1])
        assert 0 <= left < left + width <= 30
        assert 0 <= top < top + height <= 20
        cells = struct.unpack('<1024H', tilemap)
        # Every nonempty window tile is covered by its hardware mask.
        assert all(left <= i % 32 < left + width and top <= i // 32 < top + height
                   for i, cell in enumerate(cells)
                   if any(tiles[((cell & 1023) - film_dialogue.TILE_START) * 32:
                                ((cell & 1023) - film_dialogue.TILE_START + 1) * 32])
                   or (cell & 1023) - film_dialogue.TILE_START in {slot for slot, _ in patches})
        h = (left * 8 << 8) | ((left + width) * 8)
        v = (top * 8 << 8) | ((top + height) * 8)
        assert f'0x{h:04x}, 0x{v:04x}' in generated
    source = (ROOT / 'games/tbs/src/field/another_vale_film.c').read_text()
    assert 'REG_WININ = WININ_WIN0_ALL & ~WININ_WIN0_OBJ;' in source
    assert 'REG_WINOUT = WINOUT_WIN01_ALL;' in source
    assert 'IO16(0) = F->display &= ~(DISPCNT_BG1_ON | DISPCNT_WIN0_ON);' in source


def test_anonymous_prologue_uses_stock_status_column():
    hud = (ROOT / 'games/tbs/src/window/screens/party_status.c').read_text()
    assert '#define PARTY_STATUS_COLUMN_WIDTH 6' in hud
    assert 'PARTY_STATUS_PROLOGUE_WIDTH' not in hud
    assert 'members *= PARTY_STATUS_COLUMN_WIDTH;' in hud
    assert hud.count('i * PARTY_STATUS_COLUMN_WIDTH') == 5
