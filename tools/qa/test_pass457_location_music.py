"""Static audition checks, not native audio acceptance."""
from pathlib import Path
import sys
import pytest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/music'))
from compose_location_candidates import compose, THEMES, LOOP, BARS, BAR, LENGTHS

@pytest.mark.parametrize('name',THEMES)
def test_deterministic_native_audition(name):
    a,tracks=compose(name); b,_=compose(name)
    assert a==b and a[:4]==b'MThd' and a[10:14]==bytes([0,6,0,96])
    assert len(tracks)==5 and BARS==24
    for t in tracks:
        assert any(tick==LOOP and b'loopEnd' in raw for tick,_,raw in t.events)
        assert any(tick==LOOP and b'goto loop_' in raw for tick,_,raw in t.events)
        active=None
        for tick,_,raw in sorted(t.events,key=lambda e:(e[0],e[1])):
            assert 0<=tick<=LOOP
            if raw[0]&240==144:
                assert active is None and 0<=raw[1]<=127 and 0<raw[2]<128
                active=(tick,raw[1])
            elif raw[0]&240==128:
                assert active is not None and active[1]==raw[1]
                assert tick-active[0] in LENGTHS
                assert tick<LOOP
                active=None
        assert active is None

def test_distinct_location_scores():
    _,a=compose('blackmere');_,b=compose('veilrest')
    for i in range(5):
        notes=lambda t:[(tick,raw[1]) for tick,_,raw in t.events if raw[0]&240==144]
        assert notes(a[i])!=notes(b[i])
    assert THEMES['blackmere'][1]!=THEMES['veilrest'][1]

def test_not_installed_as_game_music():
    song_dir=ROOT/'games/tbs/sound/songs'
    for name in THEMES:
        assert not list(song_dir.glob(f'*{name}*candidate*'))
    assert 'ashfall_candidate_' not in (ROOT/'games/tbs/sound/song_table.s').read_text()
