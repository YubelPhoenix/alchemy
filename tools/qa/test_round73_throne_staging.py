from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab

def test_heart_southern_approach_walk_corridor():
    s = mapfab.Source.get('map_180')
    for z in range(160,192):
        for x in range(344,400):
            assert s.cell(0,x//16,z//16)[1:] == (0,0)
    for z in range(144,192):
        assert s.cell(0,344//16,z//16)[1:] == (0,0)
    assert s.cell(0,328//16,144//16)[1:] == (0,0)

def test_bottom_band_is_opt_in():
    p=ROOT/'games/tbs/src/scene/umbral_rift.c'
    code=p.read_text()
    assert 'actor | SPEAKER_WINDOW_BOTTOM_BAND' in code
    assert 'if (UMBRAL_SCENE_IS(UmbralThrone) && !GameFlag_Get(FLAG_DARK_RIFT_BEATEN))' in code
    assert '{UMBRAL_THRONE_FROM_RIFT_BATTLE, CONDITION_ALWAYS, 328, 0, 144,' in code
    messages=(ROOT/'games/tbs/src/overworld/event_commands/messages.c').read_text()
    assert 'if ((flags & SPEAKER_WINDOW_BOTTOM_BAND) == SPEAKER_WINDOW_BOTTOM_BAND)' in messages
    assert 'else if (flags & SPEAKER_WINDOW_ABOVE)' in messages
