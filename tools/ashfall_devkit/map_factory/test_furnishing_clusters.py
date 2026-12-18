import copy,json
import pytest
import dunforge,mapfab as mf,forge_qa


def fixture():
    return json.loads((mf.ROOT/'docs/round323-evidence/Dungeon-Input.json').read_text())


def test_multiple_named_clusters_and_legacy_room(tmp_path):
    _,specs,plan,report=dunforge.generate(fixture(),tmp_path)
    assert plan['architecture_review_only'] and report['status']=='passed'
    for r in report['architecture']:
        assert r['furnished_objects']==8
        assert not r['missing_cells'] and not r['unexpected_cells']
        assert [x.get('cluster') for x in r['chamber_furnishing']]==[None,'records','supplies','workbench','bulk_storage',None]
        assert r['shortcuts'][0]['cells_saved']>=40


@pytest.mark.parametrize('bad', ['duplicate','unnamed','no_focus','mixed'])
def test_repeated_clusters_guard(bad):
    d=fixture(); entries=d['architecture'][0]['furnishing']
    if bad=='duplicate': entries[2]['cluster']=entries[1]['cluster']
    elif bad=='unnamed': entries[2].pop('cluster')
    elif bad=='no_focus': entries[2].pop('focus')
    else: entries[1].pop('cluster')
    with pytest.raises(mf.FabError,match='cluster'): dunforge.Dungeon(d).floor_spec(0)


def test_cluster_operation_substitution_refused():
    spec,_=dunforge.Dungeon(fixture()).floor_spec(0)
    ops=[o for o in spec['sections'][0]['ops'] if o['op']=='furnish_outdoor']
    ops[1]['radius']+=1
    r=forge_qa.qa_spec(spec)['checks']['dungeon_architecture']
    assert r['status']=='failed' and any('differ from declared' in p for p in r['problems'])


def test_move_puzzle_actor_on_plate_refused():
    d=json.loads((mf.ROOT/'tools/ashfall_devkit/map_factory/specs/dungeon_gaol_demo.json').read_text())
    g=dunforge.Dungeon(d); spec,_=g.floor_spec(0); pz=g.puzzle[0]
    r=g.solve_puzzle(spec,pz,0)
    assert not r['problems'] and r['pushes'] is not None
    t=copy.deepcopy(spec); t['npcs'].append(dict(x=pz['target'][0],y=pz['target'][1]))
    r=g.solve_puzzle(t,pz,0)
    assert r['pushes'] is None and r['problems'] and pz['target'] in r['occupied_actor_cells']
