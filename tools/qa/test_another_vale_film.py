"""The prologue's full-screen shots: what must stay true of them without running the game."""
import re
from pathlib import Path

TBS = Path(__file__).resolve().parents[2] / 'games' / 'tbs'
FILM = (TBS / 'src/field/another_vale_film.c').read_text()
SCENE = (TBS / 'src/scene/another_vale.c').read_text()
ART = TBS / 'src/graphics/another_vale_film'


def test_every_picture_is_linked_and_declared():
    names = {p.stem for p in ART.glob('*.gfx')}
    asm = (TBS / 'src/graphics/another_vale_film.s').read_text()
    inc = (TBS / 'src/field/another_vale_film_data.inc').read_text()
    assert names and set(re.findall(r'^Film_(\w+):', asm, re.M)) - {n + '_End' for n in names} == names
    assert set(re.findall(r'const u8 Film_(\w+)\[\]', inc)) == names
    assert set(re.findall(r'\bFilm_([a-z]\w*)\b', FILM)) - {n + '_End' for n in names} <= names


def test_tiles_fit_their_layers():
    size = lambda n: (ART / (n + '.gfx')).stat().st_size
    assert size('fire_til') == size('grey_til') == size('sw_til') == 256 * 64      # an affine layer's whole reach
    assert size('c2sky_til') <= 0x6c00 and 0x6c00 + size('c2peak_til') <= 0x9000
    assert 0x9000 + size('c2bank_til') + size('veil_til') <= 0xd800
    assert 0xc000 + size('veilg_til') <= 0xf000
    assert size('wat_til') == 416 * 32


def test_the_film_stays_inside_the_maps_cells():
    assert '((struct Film *)0x02010000)' in FILM                                  # 64 KB, loaded again after it


def test_he_is_never_enlarged():
    """The Wise One is drawn from his field sprite, 32 by 32, with no scaling."""
    assert (ART / 'wo_til.gfx').stat().st_size == 4 * 32 * 32 // 2
    assert 'Film_Sprite(top & 255, 104 | 0x8000, eyes[pose] * 16 | 1 << 10)' in FILM
    assert 'if (top > -32)' in FILM


def test_skip_is_asked_after_a_stopped_shot_and_never_in_battle():
    for name in ('WALK', 'WATCH', 'SILENCE'):
        assert f'ANOTHER_VALE_{name}_ASK' in SCENE
    assert 'KEY_START' not in (TBS / 'src/battle/another_vale_battle.c').read_text()


def test_the_new_game_is_restored_on_both_ways_out():
    assert SCENE.count('sRestoreNewGame();') == 2


def test_flight_shares_ground_and_sprite_fog():
    assert 'Film_DepthFog(z >> 8)' in FILM
    assert 'haze = Film_DepthFog(z)' in FILM
    assert 'z > (item->kind < 4 ? 1500 : 800) || count >= 64' in FILM

def test_departure_is_movement_not_disappearance():
    assert 'Film_Ease(f, 450, 555, 100)' in FILM
    assert 'bob[f >> 3 & 15] - rise' in FILM


def _indexed_picture(name, width, height):
    import struct
    raw = (ART / (name + '_til.gfx')).read_bytes()
    ids = struct.unpack('<' + 'H' * (width * height // 64), (ART / (name + '_map.gfx')).read_bytes())
    tiles = [[v for b in raw[i:i+32] for v in (b & 15, b >> 4)] for i in range(0, len(raw), 32)]
    assert max(ids) < len(tiles)
    return [[tiles[ids[(y//8)*(width//8)+x//8]][(y%8)*8+x%8] for x in range(width)] for y in range(height)]


def test_aerial_clouds_are_full_width_and_unstippled():
    for name in ('veil', 'veilg'):
        pic = _indexed_picture(name, 256, 128)
        # Every column of the cloud is one opaque interval: no transparency
        # checkerboard, pinholes or reflected duplicate half.
        for x in range(256):
            column = [y for y in range(128) if pic[y][x]]
            assert column and column == list(range(column[0], column[-1]+1))
        assert any(row[:128] != row[128:][::-1] for row in pic)
    assert 'tiles[i] : 0' in FILM
    assert 'the second one mirrored' not in FILM
    assert 'EFFECT_CLOUD_ALPHA' in FILM
    assert 'edge <= 0 ? 0' in FILM
    assert 'F->flightHaze = Film_Ease(f, 160, 540, 16)' in FILM


def test_aerial_sky_blends_to_the_exact_fog_colour():
    import struct
    for name, fog in (('sky', 0x14ab), ('skyg', 0x41f0)):
        pal = struct.unpack('<16H', (ART / (name + '_pal.gfx')).read_bytes())
        assert pal[1] == fog
        raw = (ART / (name + '_til.gfx')).read_bytes()
        assert len(raw) == 768*32
        assert 0x8000 + len(raw) + 32 <= 0xf800
        # Opaque texture behind the terrain, not a narrow strip at the horizon.
        assert all((b & 15) and (b >> 4) for b in raw)
    assert '0x2144 | (16 - fog) << 16 | fog << 24' in FILM
    assert 'IO16(8) = 3 | 2 << 2 | 31 << 8' in FILM


def test_aerial_terrain_has_one_village_and_no_affine_wrap():
    for name in ('fire', 'grey'):
        data = (ART / (name + '_map.gfx')).read_bytes()
        assert len(data) == 128*128
        for y in range(128):
            row = data[y*128:(y+1)*128]
            # The central authored strip is 60 tiles; side extensions consist
            # only of the nearest four natural border tiles.
            assert set(row[:34]) <= set(row[34:38])
            assert set(row[94:]) <= set(row[90:94])
    assert '#define GROUND_X_OFFSET 272' in FILM
    assert 'cam[0] + (GROUND_X_OFFSET << 8)' in FILM
    assert 'IO16(0xc) = 2 | 8 << 8 | 3 << 14' in FILM
    assert 's32 sy = HORIZON + ((height * k + 32768) >> 16)' in FILM


def test_aerial_projection_excludes_unsupported_items_and_hides_map_edge():
    assert 'item->y >= GROUND_TOP + GROUND_HEIGHT' in FILM
    assert 'item->x >= GROUND_WIDTH' in FILM
    assert 'F->fogFar = limit < 360' in FILM
    assert 'F->fogStep = (16 << 12) / (F->fogFar - FOG_NEAR)' in FILM
    assert 'if (z >= F->fogFar)' in FILM


def test_wide_roof_spark_origins_and_palette_partition():
    import struct
    raw = (ART / 'fgB_til.gfx').read_bytes()
    def positions(name):
        data = FILM.split(f'{name}[3][12] = {{', 1)[1].split('};', 1)[0]
        return [int(v) for v in re.findall(r'\d+', data)]
    xs, ys = positions('sFilmRoofX'), positions('sFilmRoofY')
    assert len(xs) == len(ys) == 36
    for i, (x, y) in enumerate(zip(xs, ys)):
        pixel = raw[((y // 8) * 30 + x // 8) * 64 + (y % 8) * 8 + x % 8]
        house = i // 12
        assert 1 + house * 28 <= pixel < 29 + house * 28, (x, y, pixel)
    for suffix in ('A', 'B'):
        palette = (ART / f'fgB_pal{suffix}.gfx').read_bytes()
        assert len(palette) == 200 * 2
        assert max(raw) < 200
        assert struct.unpack_from('<H', palette)[0] == 0
    assert 'F->base + 201' in FILM
    assert 'Film_HouseCooling(birth, house, out)' in FILM
    assert 'age >= life || heat >= 32' in FILM
    assert 'Film_HouseLight(warm, cold, motionFrame, i, Film_HouseCooling(f, i, out))' in FILM


def test_wide_cooling_actual_c(tmp_path):
    """Compile the actual easing/cooling functions, not a Python duplicate."""
    import subprocess
    ease = FILM.split('static s32 Film_Ease(', 1)[1].split('\n}', 1)[0]
    cooling = FILM.split('static s32 Film_HouseCooling(', 1)[1].split('\n}', 1)[0]
    source = tmp_path / 'cooling.c'
    source.write_text('typedef int s32;\nstatic s32 Film_Ease(' + ease + '\n}\nstatic s32 Film_HouseCooling(' + cooling + '\n}\n' + r'''
#include <assert.h>
int main(void) {
  for (int h = 0; h < 3; h++) {
    int last = 0, start = 90 + 76*h;
    for (int f = -96; f < 600; f++) {
      int v = Film_HouseCooling(f,h,1);
      assert(Film_HouseCooling(f,h,0) == 0);
      assert(v >= last && v <= 32);
      if (f <= start) assert(v == 0);
      if (f >= start+52) assert(v == 32);
      last = v;
    }
  }
  return 0;
}
''')
    exe = tmp_path / 'cooling'
    subprocess.run(['cc', '-std=c99', '-Wall', '-Werror', str(source), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)


def test_ending_storm_layers_fit_without_overwriting_each_other():
    """The logo/door share BG0; the cloud art and both maps stay resident."""
    size = lambda n: (ART / (n + '.gfx')).stat().st_size
    assert max(size('logo_til'), size('door_til')) <= 0xa000
    assert 20 * 32 * 32 <= size('skyg_til')
    assert 0xa000 + 20 * 32 * 32 == 0xf000
    assert 0xf000 + 2 * 2048 == 0x10000
    assert 256 + 20 * 32 <= 1024
    assert max((ART / 'door_til.gfx').read_bytes()) < 240
    assert size('logo_pal') // 2 <= 240
    assert size('door_palA') == size('door_palB') <= 480
    assert 'IO16(0xa) = 2 | 2 << 2 | 31 << 8' in FILM
    assert 'IO16(8) = 1 | 1 << 7 | 30 << 8' in FILM


def test_title_clears_rain_and_door_restores_storm_layer():
    title = FILM.split('static s32 Film_Title(void)', 1)[1].split('static s32 Film_Door(void)', 1)[0]
    door = FILM.split('static s32 Film_Door(void)', 1)[1].split('/* -------------------------------------------------------------------------- */', 1)[0]
    assert title.count('Film_EndingRainInit();') == 1
    assert title.count('Film_EndingSky();') == 1
    assert 'Film_EndingRain(ENDING_RAIN_COUNT - Film_Ease(f, 0, 24, ENDING_RAIN_COUNT));' in title
    assert 'Film_EndingRain(Film_Ease(f, 0, 76, ENDING_RAIN_COUNT));' in door
    assert 'Film_Blank(' not in door
    assert 'Film_EndingRainInit(' not in door
    assert 'Film_EndingSky(' not in door
    assert 'Film_EndingBlend(0);' in door
    assert 'DISPCNT_BG1_ON | DISPCNT_OBJ_ON' in door
    assert 'Film_Ease(f, 286, 329, 32)' in door
    assert 'MUS_TITLE_AFTER_PROLOGUE' in title
    assert 'SE_THUNDER' in door


def test_film_skip_confirmation_preserves_renderer():
    prompt = FILM.split('static s32 Film_AskSkip(void)', 1)[1].split('static s32 Film_Show', 1)[0]
    vblank = FILM.split('static void Film_VBlank(void)', 1)[1].split('static void Film_Mix', 1)[0]
    assert vblank.index('if (F->paused)') < vblank.index('if (F->ready)')
    assert prompt.index('F->paused = 1') < prompt.index('Film_Copy(sFilmSkipTiles')
    assert prompt.index('Film_Copy(F->skipTileBackup') < prompt.index('F->paused = 0')
    assert prompt.index('Film_Copy(F->skipMapBackup') < prompt.index('F->paused = 0')
    assert 's32 yes = 0;' in prompt and 'KEY_B | KEY_START' in prompt
    assert 'return (gKeysPressed & KEY_START) ? Film_AskSkip() : 0;' in FILM
    assert 'STATIC_ASSERT(sizeof(struct Film) <= 0x10000);' in FILM
    assert 'Event_SetDestination' not in prompt and 'Film_Blank(' not in prompt


def test_confirmed_film_skip_does_not_ask_twice():
    watch = SCENE.split('static void Watch(s32 ask)', 1)[1].split('static void Say', 1)[0]
    walk = SCENE.split('static void Walk(s32 ask)', 1)[1].split('static void Watch', 1)[0]
    silence = SCENE.split('static void Silence(s32 ask)', 1)[1].split('s32 AnotherVale_Initialize', 1)[0]
    assert 'AskSkip()' not in watch + walk + silence
    assert 'sVale.leaving = 1;' in walk
    assert 'Leave(30);' in watch and 'Leave(30);' in silence
    assert 'KEY_START' not in (TBS / 'src/battle/another_vale_battle.c').read_text()


def test_watch_pages_are_generated_from_eventforge_and_catalogue():
    import subprocess, sys
    root = TBS.parents[1]
    subprocess.run([sys.executable, str(root / 'tools/dark_story/another_vale_repair/build_watch_dialogue.py'), '--check'], check=True)
    watch = FILM.split('static s32 Film_Sky(s32 out)', 1)[1].split('/* ---- the title', 1)[0]
    assert 'if (!out && f == WATCH_TEXT_FRAME && page < 0)' in watch
    assert 'Film_WatchPage(page);' in watch
    assert 'pageAge >= WATCH_TEXT_MIN_FRAMES' in watch
    assert 'gKeysPressed & (KEY_A | KEY_B)' in watch
    assert 'IO16(0) = F->display &= ~(DISPCNT_BG1_ON | DISPCNT_WIN0_ON)' in watch
    assert 'Film_Fade(f, frames, 16, 18)' in watch


def test_field_dialogue_order_matches_eventforge():
    import json
    root = TBS.parents[1]
    for plan, start, end in [('arrival', 'static void Walk(s32 ask)', 'static void Watch(s32 ask)'),
                             ('aftermath', 'static void Silence(s32 ask)', '// Rain, where there should be none.')]:
        beats = json.loads((root / f'tools/ashfall_devkit/scene/plans/another_vale_{plan}.json').read_text())['beats']
        expected = [b['field_message'] for b in beats if 'field_message' in b]
        block = SCENE.split(start, 1)[1].split(end, 1)[0]
        assert re.findall(r'Say\((MsgAnotherVale\w+),', block) == expected


def test_title_cuts_directly_to_bedroom():
    scene = SCENE
    assert 'Film(FILM_RISE, FILM_TITLE, 0)' in scene
    assert 'Film(FILM_RISE, FILM_DOOR, 0)' not in scene
    assert 'Film_Ease(f, 294, 329, 32)' in FILM


def test_jenna_calls_for_felix_not_garet():
    """The native character-name controls are one-based: Felix is 5, Isaac 1."""
    catalogue = (Path(__file__).resolve().parents[2] / 'games/tbs/text/en.po').read_text()
    assert 'msgid "00106"\nmsgstr "Felix"' in catalogue
    assert 'msgctxt "MsgAnotherValeNames"\nmsgid "13841"\nmsgstr "{actor_name:5}?\\n{actor_name:1}?{end_wait}"' in catalogue
    assert 'msgctxt "MsgAnotherValeArrivalNames"\nmsgid "13921"\nmsgstr "{actor_name:5}?!\\n{actor_name:1}?!{end_wait}"' in catalogue


def test_flight_multibank_sky_uses_only_free_palette_and_vram():
    import struct
    for name, ground in (('flight_sky', 'fire'), ('flight_skyg', 'grey')):
        raw = (ART / (name + '_til.gfx')).read_bytes()
        entries = struct.unpack('<768H', (ART / (name + '_map.gfx')).read_bytes())
        pal = struct.unpack('<128H', (ART / (name + '_pal.gfx')).read_bytes())
        assert len(raw) == 768 * 32
        assert 0x8000 + len(raw) + 32 <= 0xf800
        assert (ART / (ground + '_pal.gfx')).stat().st_size <= 128 * 2
        assert all((entry & 1023) == i and 8 <= entry >> 12 <= 15 for i,entry in enumerate(entries))
        assert len(set(e >> 12 for e in entries)) == 8
        assert len(set(pal)) > 32
        assert all((b & 15) and (b >> 4) for b in raw)
        assert max((ART / (ground + '_til.gfx')).read_bytes()) < 128
    assert 'COLOURS(Film_flight_sky_pal, 128);' in FILM
    assert 'COLOURS(Film_flight_skyg_pal, 128);' in FILM
    assert 'Film_Copy(Film_skyg_til, VRAM_AT(ENDING_SKY_VRAM)' in FILM

def test_distinct_doors_or_six_ash_start_the_watch():
    assert 'WALK_FRAMES_MAX' not in SCENE and 'RAISED_TIME_IS_UP' not in SCENE
    assert SCENE.count('TheWiseOneIsWatching();') == 2
    touch = SCENE.split('static void TouchAsh(s32 id)')[1].split('static const struct Trigger')[0]
    assert 'sVale.crumbled == ALL_ASH' in touch and 'CrumbleAsh(i)' in touch
    assert 'FieldMessage_Show' not in touch and SCENE.count('EVENT(TouchAsh)') == 6
    assert 'sVale.crumbled |= 1 << i' in SCENE
    doors = SCENE.split('static void TryDoor(', 1)[1].split('static void DoorNorthwest', 1)[0]
    assert '#define DOORS_TO_TRY 3' in SCENE
    assert 'if (!(sVale.doorBits & (1 << door)))' in doors
    assert 'sVale.doorsTried >= DOORS_TO_TRY' in doors and 'TheWiseOneIsWatching();' in doors
    assert 'Actor_WalkToAndWait(ACTOR_JENNA, x, z - 24)' in SCENE
    assert 'Actor_SetSpriteFlags(fire, 0);' in SCENE


def test_prologue_interactions_and_skip_are_separate():
    headers = TBS / 'include'
    manager = (TBS / 'src/overworld/overworld/scene_manager.c').read_text()
    def constant(filename, name):
        return int(re.search(r'#define ' + name + r'\s+(\d+)', (headers / filename).read_text())[1])
    assert constant('another_vale.h', 'ANOTHER_VALE_SKIP_REQUEST') != constant(
        'scene_tables.h', 'FIELD_RAISED_TRIGGER_MENUS')
    assert 'FIELD_RAISED_TRIGGER_MENUS' not in SCENE
    assert 'TRIGGER_RAISED, ANOTHER_VALE_SKIP_REQUEST' in SCENE
    assert 'ANOTHER_VALE_SKIP_REQUEST' in manager.split('else if (work->pauseMenu != 0)')[1]
    assert 'ACTOR_NOT_TARGETED' not in SCENE.split('static void PrepareAsh')[1].split('\n}')[0]
    for i in range(6):
        assert f'TRIGGER_TALK, ACTOR_FIRST_ASH + {i}, CONDITION_ALWAYS' in SCENE
