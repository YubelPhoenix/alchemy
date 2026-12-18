"""Settlement builder: the game's own movement rules, honest layers, and the faults the author named (rows, boxes, bare ground)."""
import json, sys
from pathlib import Path
import pytest
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import settlement as s

SPECS = {p.stem: json.loads(p.read_text()) for p in sorted((HERE / 'specs/settlements').glob('*.json'))}


@pytest.fixture(scope='module', params=sorted(SPECS))
def village(request):
    got, lost = s.best(SPECS[request.param], 45)
    assert got, lost
    return got[0][2], got[0][3]


def test_every_door_and_person_is_reached_by_the_games_own_rules(village):
    assert s.walked(village[0])[1] == []


def test_nobody_is_drawn_behind_the_step_they_stand_on(village):
    """Nythera, December 15: steps and decks on the front layer hid Isaac."""
    assert s.covered(village[0]) == []


def test_houses_stand_in_no_row_and_no_screen_is_bare(village):
    v, m = village
    assert m['houses'] >= 4 and m['kinds'] >= 2
    assert m['same_row'] <= 1 and m['even_gaps'] <= max(1, m['houses'] // 4) and m['bare_screen'] <= .6


def test_the_wood_closes_the_village_but_not_its_gate(village):
    v, _ = village
    rim = [(x, y) for x in range(v.W) for y in range(v.H) if x in (0, v.W - 1) or y in (0, v.H - 1)]
    open_ = {c for c in rim if v.walk(*c) is not None}
    assert v.entry in open_ and all(abs(x - v.entry[0]) <= 4 and y == v.H - 1 for x, y in open_)


def test_the_same_site_is_always_the_same_village():
    spec = SPECS['eldermere_candidate']; got, _ = s.best(spec, 12); a = got[0][2]; b = s.Village(spec, a.seed)
    assert a.cells == b.cells and a.doors == b.doors and a.people == b.people


def test_map_files_reload_as_the_same_map(village, tmp_path):
    v, _ = village; r = s.write(v, tmp_path / 'map'); m, *_ = s.native(v)
    grid = s.viewer.grid((tmp_path / 'map/map.txt').read_text())[1]
    assert r['metatiles'] <= 1024 and v.comp.report()['tiles'] <= 1024
    assert all(tuple(grid[y * 128 + x][1:]) == tuple(m.cells[y * 128 + x][1:]) for y in range(v.H) for x in range(v.W))


def test_it_never_writes_into_the_game(tmp_path):
    p = tmp_path / 's.json'; p.write_text(json.dumps(SPECS['eldermere_candidate']))
    with pytest.raises(SystemExit): s.main([str(p), '--out', str(s.mapfab.ROOT / 'games/tbs/src/map/x')])


def test_townforge_exposes_detached_settlement_command(monkeypatch, tmp_path):
    import townforge
    calls = []
    monkeypatch.setattr(s, 'main', lambda args: calls.append(args) or 0)
    spec = HERE / 'specs/settlements/eldermere_candidate.json'
    assert townforge.main(['settlement', str(spec), '--out', str(tmp_path),
                           '--best', '12', '--seed', '4', '--map']) == 0
    assert calls == [[str(spec), '--out', str(tmp_path), '--best', '12',
                      '--seed', '4', '--map']]


def test_games_root_itself_is_not_an_output_destination():
    spec = HERE / 'specs/settlements/eldermere_candidate.json'
    with pytest.raises(SystemExit, match='candidates'):
        s.main([str(spec), '--out', str(s.mapfab.ROOT / 'games')])


def test_explicit_seed_cannot_bypass_native_movement_validation(monkeypatch, tmp_path):
    monkeypatch.setattr(s, 'Village', lambda spec, seed: object())
    monkeypatch.setattr(s, 'walked', lambda village: (set(), [(1, 1)]))
    spec = HERE / 'specs/settlements/eldermere_candidate.json'
    with pytest.raises(SystemExit, match='walking or layer rules'):
        s.main([str(spec), '--out', str(tmp_path / 'candidate'), '--seed', '1'])
    assert not (tmp_path / 'candidate').exists()


def test_water_runs_downhill_and_every_bridge_leads_somewhere():
    got, lost = s.best(SPECS['eldermere_stream'], 45); assert got, lost
    v = got[0][2]; rows = {y for _, y in v.water}
    assert len(v.built) >= 6 and len(v.falls) == v.n - 1 and {0, v.H - 1} <= rows
    assert all(any((x + a, y + 1) in v.water for a in range(-3, 6)) for x, y in v.water if y < v.H - 1 and v.level(x, y)[1] == 'ground' and v.level(x, y + 1)[1] == 'ground')
    assert all(v.walk(*c) is None for c in v.water if v.taken[c] == 'water')
    for (x, y), far in zip(v.bridges, v.far):
        assert all(v.walk(x + a, y + 2) is not None for a in range(9)) and far in v.ways
        a = 1 if far[0] > v.centre[0] else -1
        assert any((c[0] - far[0]) * a >= 0 for c in [d['at'] for d in v.doors] + v.stairs + [f['at'] for f in v.fields] + [(f['at'][0] + f['at'][2],) for f in v.fields])


def test_the_atmosphere_it_places_is_a_spec_the_other_tool_takes(village):
    sys.path.insert(0, str(HERE.parent)); from atmosphere import ambient
    v, _ = village; spec = s.ambient(v, 'x', 'Test'); grid = s.SimpleNamespace(W=v.W, H=s.native(v)[0].gz1, cell=lambda l, x, y: (0, 0, 0))
    ambient.validate(spec, grid)
    assert not v.p['people'] or v.kit.get('flat_roofs') or sum(e['kind'] == 'smoke' for e in spec['emitters']) >= 2
