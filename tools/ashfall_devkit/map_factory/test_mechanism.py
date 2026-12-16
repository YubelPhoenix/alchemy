import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mechanism as mc  # noqa: E402

GALLERY = json.loads((HERE / 'specs/aqueduct/gallery_mechanism.json').read_text())
REGULATOR = json.loads((HERE / 'specs/aqueduct/regulator_mechanism.json').read_text())


def test_aqueduct_mechanisms_are_sound():
    assert mc.check(GALLERY) == [] and mc.check(REGULATOR) == []
    assert [s['name'] for s in mc.order(GALLERY)] == ['West', 'Outlet', 'East']


def test_generated_c_keeps_the_aqueducts_rules():
    c = mc.to_c(GALLERY)
    east = c['functions'][c['functions'].index('static void AqueductEast'):]
    # East needs every earlier step, not only the one it names
    assert '!GameFlag_Get(FLAG_AQUEDUCT_OUTLET)' in east and '!GameFlag_Get(FLAG_AQUEDUCT_WEST)' in east
    assert 'Apply(sAqueductEast); GameFlag_Set(FLAG_AQUEDUCT_EAST); Event_PlaySong(SE_SWITCH);' in east
    assert c['functions'].count('Event_Start();') == c['functions'].count('Event_End();') == 3
    entry = c['on_entry']
    assert entry.index('Apply(sAqueductWest)') < entry.index('Apply(sAqueductOutlet)') < entry.index('Apply(sAqueductEast)')
    assert '{EXAMINE_TRIGGER(EXAMINE_SILENT),52,CONDITION_ALWAYS,EVENT(AqueductEast)},' in c['trigger_rows']
    reg = mc.to_c(REGULATOR)
    assert 'Apply(' not in reg['functions'][:reg['functions'].index('static void AqueductDrain')]   # the gauge only reads


def test_cycles_unknown_steps_and_missing_text_are_refused():
    loop = dict(GALLERY, steps=[dict(s, requires=['East'] if s['name'] == 'West' else s['requires']) for s in GALLERY['steps']])
    assert any('circle' in p for p in mc.check(loop))
    ghost = dict(GALLERY, steps=GALLERY['steps'][:1] + [dict(GALLERY['steps'][1], requires=['Nowhere'])])
    assert any('unknown step Nowhere' in p for p in mc.check(ghost))
    mute = dict(GALLERY, steps=[dict(GALLERY['steps'][0], done='MsgNeverWritten')])
    assert any('MsgNeverWritten' in p for p in mc.check(mute))
    no_need = dict(GALLERY, steps=GALLERY['steps'][:1] + [{k: v for k, v in GALLERY['steps'][1].items() if k != 'need'}])
    assert any('"need" message' in p for p in mc.check(no_need))


def test_solve_block_follows_the_order():
    reg = dict(REGULATOR, steps=[dict(s, at=[10, 6], opens=[[16, 6, 13, 13]]) if s['name'] == 'Drain' else s
                                 for s in REGULATOR['steps']])
    p = mc.solve_puzzles(reg)
    assert [x['key'] for x in p] == ['Gauge', 'Drain']
    assert p[1]['requires'] == ['Gauge'] and p[1]['opens'] == {'f1': [[16, 6, 13, 13]]}
