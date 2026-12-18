"""Opening audio ownership and cue timing; native listening remains separate."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'games/tbs'
SCENE = (ROOT / 'src/scene/another_vale.c').read_text()
FILM = (ROOT / 'src/field/another_vale_film.c').read_text()
SONGS = dict((name, int(n)) for name, n in re.findall(r'#define ((?:SE|MUS)_\w+) (\d+)', (ROOT / 'include/songs.h').read_text()))
PLAYERS = [int(player) for player in re.findall(r'^\s*song\s+\S+,\s*(\d+)', (ROOT / 'sound/song_table.s').read_text(), re.M)]


def player(song):
    return PLAYERS[SONGS[song]]


def test_ambient_ownership_without_sustained_hiss():
    assert player('SE_AMBIENT_WIND') == player('SE_AMBIENT_WATER') == player('SE_FLAME_FLARE') == 3
    assert 'SE_AMBIENT_WIND' not in SCENE + FILM
    for knock in ('SE_RATTLE', 'SE_THUMP', 'SE_CLATTER', 'SE_CRACK'):
        assert player(knock) == 3
    door = SCENE.split('static void TryDoor(')[1].split('static void DoorNorthwest')[0]
    assert door.index('Event_PlaySong(sound);') < door.index('Event_End();')
    assert 'Event_PlaySong(SONG_FADE_OUT_ACTION_SE); /* no sustained noise-channel wind */' in SCENE


def test_crumble_cue_is_proximity_gated_and_does_not_replace_wind():
    assert player('SE_DUST_PUFF') != player('SE_AMBIENT_WIND')
    ash = SCENE.split('static s32 CrumbleAsh(s32 i)')[1].split('static void PondReflection')[0]
    assert ash.index('dx * dx + dz * dz > 28 * 28') < ash.index('Event_PlaySong(SE_DUST_PUFF);') < ash.index('Import_ActorSetAnimation(id, 2 + i * 2);')
    assert 'if (sVale.crumbled == ALL_ASH)\n    Event_PlaySong(SONG_FADE_OUT_ACTION_SE)' in ash
    pond = SCENE.split('static void PondReflection(void)')[1].split('static void TheWiseOneIsWatching')[0]
    assert pond.index('Pause(60)') < pond.index('Event_PlaySong(SE_DRIP);') < pond.index('Import_ActorSetAnimation(ACTOR_WISE_ONE, 1);')


def test_cinematic_audio_preserves_rain_and_silent_departure():
    flight = FILM.split('static s32 Film_Flight(s32 grey)')[1].split('static s32 Film_People')[0]
    assert 'if (!grey && f == 24)\n      Sound_PlaySongFar(SE_FLAME_FLARE);' in flight
    assert 'SE_AMBIENT_WIND' not in flight
    sky = FILM.split('static s32 Film_Sky(s32 out)')[1].split('static void Film_EndingRainInit')[0]
    assert 'if (!out && f == 50)\n      Sound_PlaySongFar(SE_RUMBLE);' in sky
    assert 'if (!out && f == 150)\n      Sound_PlaySongFar(SONG_FADE_OUT_ACTION_SE);' in sky
    title = FILM.split('static s32 Film_Title(void)')[1].split('static s32 Film_Door')[0]
    assert 'if (f == 24)\n      Sound_PlaySongFar(MUS_TITLE_AFTER_PROLOGUE | SONG_FLAG_FADE_IN);' in title
    assert player('SE_THUNDER') != player('SE_AMBIENT_WATER')
    leave = SCENE.split('static void Leave(s32 whiteFrames)')[1].split('static void MenuButton')[0]
    assert leave.index('SONG_FADE_OUT_ACTION_SE') < leave.index('sRestoreNewGame();')


def test_author_approved_prox_music_exception():
    # R644: original Prox melody before battle; battle and title unchanged.
    scene_tracks = set(re.findall(r'\bMUS_\w+', SCENE))
    film_tracks = set(re.findall(r'\bMUS_\w+', FILM))
    assert scene_tracks == {'MUS_ANOTHER_VALE_DOOM', 'MUS_SILENCE', 'MUS_FELIX_LEAPS_AFTER_SHEBA'}
    assert film_tracks == {'MUS_TITLE_AFTER_PROLOGUE'}
    opening = SCENE.split('static void Opening(void)')[1].split('static void Walk(s32 ask)')[0]
    walk = SCENE.split('static void Walk(s32 ask)')[1].split('static void Watch(s32 ask)')[0]
    assert 'MUS_FELIX_LEAPS_AFTER_SHEBA' not in opening
    assert walk.index('Event_PlaySong(MUS_FELIX_LEAPS_AFTER_SHEBA | SONG_FLAG_FADE_IN);') < walk.index('Say(MsgAnotherValeArrival, 30);')


def test_native_jenna_voice_and_film_speech_preference():
    assert 'Message_SetVoiceFromActor(ACTOR_JENNA);' in SCENE
    assert 'Event_ShowMessage(ACTOR_JENNA, 0);' in SCENE
    assert 'if (sound && gSaveBlock.speech)' in FILM
    assert 'Sound_PlaySongFar(sound);' in FILM
    rules=(ROOT/'src/overworld/scene_rules.s').read_text()
    assert 'scene_music AnotherVale, -1, -1, 19' in rules
    for entry in (5,9):
        assert f'scene_music AnotherVale, {entry}, -1, 72' in rules
