"""Reject unverifiable regional plans before the emulator is started."""
import copy
import json
from pathlib import Path
import pytest
from naval_region_acceptance import validate_plan, Fail

PLAN = json.loads((Path(__file__).parent / 'data/naval-region-mainland-control.json').read_text())

def test_known_mainland_route():
    validate_plan(PLAN)

@pytest.mark.parametrize('key', ['rom_sha256','elf_sha256','base_save_sha256'])
def test_artifact_pins_required(key):
    plan=copy.deepcopy(PLAN); del plan[key]
    with pytest.raises(Fail): validate_plan(plan)

@pytest.mark.parametrize('edit', [
    lambda p: p.update(start=None),
    lambda p: p['steps'][0].update(action='land'),
    lambda p: p['steps'][1].update(end=[6216,3000]),
    lambda p: p['steps'][1].update(key='LEFT'),
    lambda p: p['steps'][1].update(frames=True),
    lambda p: p['steps'][4].update(end=[6191,3000]),
    lambda p: p['steps'][3].update(expected_flags={'0x999':1}),
    lambda p: p['steps'][3].update(expected_flags={'0xb40':True}),
    lambda p: p['steps'][5].update(end=[6180,3000]),
    lambda p: p['steps'].pop(5),
    lambda p: p['steps'].__delitem__(slice(1,3)),
    lambda p: p['steps'].extend([{'action':'board','end':[6216,3000]}, {'action':'sail','key':'RIGHT','frames':32,'end':[6256,3000]},{'action':'land','end':[6280,3000]}]),
])
def test_invalid_plans_fail_closed(edit):
    plan=copy.deepcopy(PLAN);edit(plan)
    with pytest.raises(Fail): validate_plan(plan)
