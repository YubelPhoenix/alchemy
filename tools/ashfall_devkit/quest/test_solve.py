"""Solvability checker tests on small hand-made grids (no map build needed)."""
import solve


def grid(rows):
    return {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '.'}


BASE = {'f1': grid(['......',
                    '......',
                    '......']),
        'f2': grid(['......',
                    '......'])}


def plan(**kw):
    p = dict(start=['f1', 0, 0], goal=['f2', 5, 1], links=[['f1', 5, 2, 'f2', 0, 0]], puzzles=[])
    p.update(kw); return p


def test_open_path_needs_no_puzzle():
    r = solve.solve(plan(), BASE)
    assert r['solvable'] and r['order'] == []


def test_water_on_floor1_drained_by_puzzle_on_floor1():
    p = plan(blocked={'f1': [[3, 0, 1, 3]]},
             puzzles=[{'key': 'sluice', 'floor': 'f1', 'at': [1, 1], 'opens': {'f1': [[3, 0, 1, 3]]}}])
    r = solve.solve(p, BASE)
    assert r['solvable'] and r['order'] == ['sluice']


def test_chain_requires_order():
    p = plan(blocked={'f2': [[3, 0, 1, 2]]},
             puzzles=[{'key': 'second', 'floor': 'f2', 'at': [1, 1], 'opens': {'f2': [[3, 0, 1, 2]]}, 'requires': ['first']},
                      {'key': 'first', 'floor': 'f1', 'at': None}])
    r = solve.solve(p, BASE)
    assert r['solvable'] and r['order'] == ['first', 'second']


def test_unreachable_puzzle_reported():
    p = plan(blocked={'f1': [[3, 0, 1, 3]]},
             puzzles=[{'key': 'behind', 'floor': 'f1', 'at': [5, 1], 'opens': {'f1': [[3, 0, 1, 3]]}}])
    r = solve.solve(p, BASE)
    assert not r['solvable'] and r['unreachable'] == ['behind']


def test_cast_does_not_teleport_back_through_closed_gate():
    base={'f1':grid(['.......'])}
    p=plan(start=['f1',0,0],goal=['f1',0,0],links=[],goal_requires=['seal'],
           puzzles=[dict(key='seal',floor='f1',at=[5,0],cast_from=[[5,0]],closes={'f1':[[3,0,1,1]]})])
    assert not solve.solve(p,base)['solvable']
    p['goal']=['f1',6,0]
    r=solve.solve(p,base)
    assert r['solvable'] and r['cast_positions']==[['f1',5,0]]


def test_state_changes_follow_cast_order_not_declaration_order():
    base={'f1':grid(['.......'])}
    p=plan(start=['f1',0,0],goal=['f1',6,0],links=[],goal_requires=['open','close'],
           puzzles=[dict(key='open',floor='f1',at=[1,0],requires=['close'],opens={'f1':[[3,0,1,1]]}),
                    dict(key='close',floor='f1',at=[1,0],closes={'f1':[[3,0,1,1]]})])
    assert solve.solve(p,base)['order']==['close','open']


def test_blocked_start_not_a_free_movement_seed():
    p=plan(blocked={'f1':[[0,0,1,1]]})
    assert solve.solve(p,BASE)['reason']=='blocked start'


def test_explicit_cast_side_matters():
    p=plan(blocked={'f1':[[3,0,1,3]]},puzzles=[dict(key='sluice',floor='f1',at=[3,1],cast_from=[[4,1]],opens={'f1':[[3,0,1,3]]})])
    assert not solve.solve(p,BASE)['solvable']
