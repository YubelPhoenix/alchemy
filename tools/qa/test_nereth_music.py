"""Nereth's own music (docs/nereth-places-and-story.md, "Nereth's music")."""
import sys, re
from pathlib import Path
R = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R/'tools/music')); G = R/'games/tbs'
import compose_nereth as C, compose_dark as D
SLOT = dict(overworld=31, heart_battle=13, port_veylan=32, eldermere=44, eldermere_helped=45, caer_vareth=46, battle=35, boss=36, vaelen=37, maelis=38, maelis_battle=48, veyra=39, veyra_battle=49, ash_jenna_battle=57, kegare_battle=65, jezera_battle=66, aja_battle=68, mystery_battle=69)
def test_the_songs_in_the_game_are_the_ones_in_the_score():
    for n, f in C.PIECES.items(): assert (G/f'sound/songs/mus_nereth_{n}.mid').read_bytes() == f().bytes(), n
def test_slots():
    t = re.findall(r'^\tsong (\w+),', (G/'sound/song_table.s').read_text(), re.M)
    for n, k in SLOT.items(): assert t[k] == f'sound_{k:03d}' and C.PIECES[n]().slot == k
def test_each_place_plays_what_is_happening_in_it():
    w = (G/'src/field/ashfall_worlds.c').read_text().split('int AshfallWorlds_Music')[1].split('\n}')[0]
    for a, b in (('LowerWorld', 'LAMP'), ('HarbourMercy', 'LAMP'), ('NorthroadCaerVarethIn10', 'SEALS')): assert re.search(a+r'[^;]*MUS_NERETH_'+b, w)
    assert 'GameFlag_GetFar(FLAG_ELDERMERE_LEVY_RESOLVED) ? MUS_NERETH_BREAD : MUS_NERETH_LEVY' in w and 'AshfallWorlds_Music' in (G/'src/overworld/overworld/encounter.c').read_text()
def test_every_piece_fits_the_player():
    for f in (*C.PIECES.values(), *C.DRAFTS.values()):
        s = f(); assert 1 <= len(s.tracks) <= 10 and len(s.chords) == s.bars
