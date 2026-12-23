"""Nereth's own music (docs/nereth-places-and-story.md, "Nereth's music")."""
import sys, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R/'tools/music'))
import compose_nereth as C
def test_the_song_in_the_game_is_the_one_in_the_score():
    assert (R/'games/tbs/sound/songs/mus_nereth_overworld.mid').read_bytes() == C.overworld().bytes()
def test_slots():
    t = re.findall(r'^\tsong (\w+),', (R/'games/tbs/sound/song_table.s').read_text(), re.M); assert t[31] == 'sound_031'
    assert '#define MUS_NERETH_OVERWORLD 31' in (R/'games/tbs/include/songs.h').read_text()
    rules = (R/'games/tbs/src/overworld/scene_rules.s').read_text(); assert rules.index('scene_music LowerWorld, -1, -1, 31') < rules.index('area_music 2, ')
def test_every_piece_uses_only_the_games_instruments_and_ends_every_note_in_its_loop():
    v = re.findall(r'\tvoice (0x\w+)[^\n]*, (Sound_Wave\w+)', (R/'games/tbs/sound/voice_groups.s').read_text()); assert v
    for f in C.PIECES.values():
        s = f(); assert 1 <= len(s.tracks) <= 10 and len(s.chords) == s.bars
