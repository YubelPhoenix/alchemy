import copy, json, os, subprocess, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent)); import scene_gen as sg
EX = json.loads((Path(__file__).parent / 'examples/proving_ground.json').read_text())
TREE = Path(os.environ.get('ASHFALL_TREE', '/home/claude/native245'))
def bad(mut):
    c = copy.deepcopy(EX); mut(c)
    with pytest.raises(SystemExit): sg.validate(c)
def test_example_valid(): sg.validate(copy.deepcopy(EX))
def test_missing_key(): bad(lambda c: c.pop('scenes'))
def test_duplicate_scene(): bad(lambda c: c['scenes'].append(copy.deepcopy(c['scenes'][0])))
def test_bad_name(): bad(lambda c: c['scenes'][0].update(name='bad name'))
def test_requires_reuse_map(): bad(lambda c: c['scenes'][0].pop('reuse_map_of'))
def test_no_entrance(): bad(lambda c: c['scenes'][0].update(entrances=[]))
def test_negative_coordinate(): bad(lambda c: c['scenes'][0]['entrances'][0].update(x=-1))
def test_bad_facing(): bad(lambda c: c['scenes'][0]['entrances'][0].update(facing='UP'))
def test_duplicate_entrance(): bad(lambda c: c['scenes'][0]['entrances'].append(copy.deepcopy(c['scenes'][0]['entrances'][0])))
def test_missing_target_entrance(): bad(lambda c: c['scenes'][0]['exits'][0].update(entrance=9))
def test_non_reciprocal_rejected(): bad(lambda c: c['scenes'][1].update(exits=[]))
def test_one_way_allowed():
    c = copy.deepcopy(EX); c['scenes'][1]['exits'] = []; c['scenes'][0]['one_way'] = True; sg.validate(c)
def test_unknown_message(): bad(lambda c: c['scenes'][0]['actors'][0].update(say='nope'))
def test_bad_sprite(): bad(lambda c: c['scenes'][0]['actors'][0].update(sprite='sprite'))
needs = pytest.mark.skipif(not (TREE / 'games/tbs/src/field/scenes.s').exists(), reason='Pass 245 tree absent')
def clone(tmp):
    w = tmp / 'w'; subprocess.run(['git', 'clone', '-q', str(TREE), str(w)], check=True); return w
@needs
def test_apply_appends_only(tmp_path):
    w = clone(tmp_path); cp = tmp_path / 'c.json'; cp.write_text(json.dumps(EX)); sg.run(['x', 'apply', str(cp), str(w)])
    d = subprocess.check_output(['git', '-C', str(w), 'diff', '--numstat'], text=True).split('\n')
    assert all(l.split('\t')[1] == '0' for l in d if l), 'generator must not delete or edit existing lines'
    assert 'AshfallProvingHall' in (w / 'games/tbs/src/field/scenes.s').read_text()
@needs
def test_existing_scene_ids_unshifted(tmp_path):
    import re
    w = clone(tmp_path); cp = tmp_path / 'c.json'; cp.write_text(json.dumps(EX)); sg.run(['x', 'apply', str(cp), str(w)])
    names = lambda p: re.findall(r'^\tscene (\w+),', (p / 'games/tbs/src/field/scenes.s').read_text(), re.M)
    a, b = names(TREE), names(w); assert b[:len(a)] == a and b[len(a):] == ['AshfallProvingHall', 'AshfallProvingYard']
@needs
def test_map_from_other_family_rejected(tmp_path):
    w = clone(tmp_path); c = copy.deepcopy(EX); c['scenes'][0]['reuse_map_of'] = 'Vale'; cp = tmp_path / 'c.json'; cp.write_text(json.dumps(c))
    with pytest.raises(SystemExit): sg.run(['x', 'apply', str(cp), str(w)])
@needs
def test_second_apply_rejected(tmp_path):
    w = clone(tmp_path); cp = tmp_path / 'c.json'; cp.write_text(json.dumps(EX)); sg.run(['x', 'apply', str(cp), str(w)])
    with pytest.raises(SystemExit): sg.run(['x', 'apply', str(cp), str(w)])
