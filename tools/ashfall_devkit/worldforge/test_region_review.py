"""Regional review regressions; no geography or runtime writes."""
import json
from pathlib import Path
import sys
import numpy as np
import pytest
from PIL import Image, PngImagePlugin
sys.path.insert(0,str(Path(__file__).resolve().parent))
import region_review as r
import sites


def plan():
    return dict(region=[0,0,64,64],existing_port=dict(icon=[8,32],return_position=[8,12]),
                sites=[dict(slug='town',scene='NorthroadTown',entrance=1,map_row=12,
                            world_icon_position=[32,32],candidate_return=[32,12])])


def test_trigger_avoiding_routes_connected():
    rep=r.routes(plan(),np.ones((16,16),bool),12)
    assert not rep['problems'] and len(rep['routes'])==4
    assert all(x['distance_px']>0 for x in rep['routes'])


def test_routes_reject_return_inside_other_trigger():
    p=plan();p['sites'][0]['candidate_return']=[8,32]
    rep=r.routes(p,np.ones((16,16),bool),12)
    assert 'town: return inside modeled contact zone' in rep['problems']


def test_overlapping_contact_zones():
    p=plan();p['sites'][0]['world_icon_position']=[12,32]
    assert any('overlapping' in s for s in r.routes(p,np.ones((16,16),bool),12)['problems'])


def test_triggers_can_block_otherwise_connected_corridor():
    p=plan();p['sites'][0]['world_icon_position']=[32,32];p['sites'][0]['candidate_return']=[48,32]
    p['existing_port']['return_position']=[20,32]
    dry=np.zeros((16,16),bool);dry[8,:]=True
    p['sites'].append(dict(slug='far',world_icon_position=[56,32],candidate_return=[44,32]))
    rep=r.routes(p,dry,8)
    assert any(x['origin']=='port' and x['destination']=='far' and x['distance_px'] is None for x in rep['routes'])


def test_unaligned_point_fails():
    p=plan();p['sites'][0]['candidate_return']=[33,12]
    with pytest.raises(ValueError,match='aligned'): r.routes(p,np.ones((16,16),bool),12)


def test_visual_identity_ignores_png_metadata_and_invisible_colors(tmp_path):
    a=Image.new('P',(32,32));a.putpalette([0,0,0,255,0,0]+[0]*762);a.putpixel((12,12),1)
    a.save(tmp_path/'a.png',transparency=0)
    meta=PngImagePlugin.PngInfo();meta.add_text('description','same pixels different file')
    a.putpalette([123,222,10,255,0,0]+[0]*762);a.save(tmp_path/'b.png',transparency=0,pnginfo=meta)
    assert sites.digest(tmp_path/'a.png')!=sites.digest(tmp_path/'b.png')
    assert r.icon_identity(tmp_path/'a.png')==r.icon_identity(tmp_path/'b.png')
    assert r.icon_identity(tmp_path/'a.png')['visible_pixels']==1


def test_unknown_condition_fails_closed():
    with pytest.raises(ValueError,match='unreviewed'): r.select('#if UNKNOWN\nx\n#endif',{})


def test_switches_select_one_branch():
    assert r.select('#if A\nx\n#else\ny\n#endif',{'A':False})=='y'


def source_fixture(root, reciprocal=True):
    def put(path,data):
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(data)
    put(r.WORLD,'''enum { CONTACT_LAST_ACTOR = 9 };
struct ActorTemplate gWorldMapActorTemplates[] = {
{ ACTOR },
#if ASHFALL_NAVAL_EASTERN
{ DOCK },
#else
{ ALT },
#endif
{ SCENE_TABLE_END },
};
u32 gWorldMapExits[] = {
'''+('SCENE_EXIT(TO_TOWN, NorthroadTown, 1),\n' if reciprocal else '')+'''};
struct SceneEntrance gWorldSceneEntrances[] = {
{FROM_TOWN, CONDITION_ALWAYS, 32, 0, 12, FACING_SOUTH},
};
''')
    put(r.HEADER,'enum { ACTOR_FIRST_PLACED = 8 };')
    put(r.NAVAL,'#define ASHFALL_NAVAL_EASTERN 1\n#define ASHFALL_NAVAL_CAMPAIGN_DRAFT 1\n')
    put(r.LOCAL,'''static struct SceneEntrance sNorthroadTownEntrances[] = {
{1, CONDITION_ALWAYS, 24, 0, 24},
};
static u32 sNorthroadTownExits[] = {
'''+('SCENE_EXIT(1, WorldMap, FROM_TOWN),\n' if reciprocal else '')+'};\n')
    put(r.SCENES,'scene NorthroadTown, 0x44f, 0x11, 2, 0xc\n')


def test_source_reciprocal_and_capacity(tmp_path):
    source_fixture(tmp_path);p=plan();rep=r.source_review(p,tmp_path)
    assert rep['sites'][0]['reciprocal_table_records']
    assert rep['actor_budget']['unused_append_slots']==0
    assert rep['actor_budget']['append_only_shortfall']==1
    p['sites'][0]['candidate_return']=[32,16]
    assert r.source_review(p,tmp_path)['missing_reciprocal_records']==1


def test_uninstalled_scene_is_not_reciprocal(tmp_path):
    source_fixture(tmp_path,False);rep=r.source_review(plan(),tmp_path)
    assert rep['missing_reciprocal_records']==1 and rep['sites'][0]['local_entrance_exists']


def test_map_row_mismatch(tmp_path):
    source_fixture(tmp_path);p=plan();p['sites'][0]['map_row']=13
    assert r.source_review(p,tmp_path)['problems']


def test_real_source_inventory():
    root=sites.ROOT; p=json.loads((root/'docs/round281-evidence/Varethia-Regional-Contract.json').read_text())
    rep=r.source_review(p,root)
    budget=rep['actor_budget']
    assert budget['ordinary_templates']<=budget['capacity']
    assert budget['unused_append_slots']==budget['capacity']-budget['ordinary_templates']
    assert len(rep['sites'])==len(p['sites'])
    assert not rep['problems']
    # Port Veylan has no place on the surface since R664, so its old record must be gone.
    p['sites']=[dict(slug='port',scene='NorthroadPortVeylan',entrance=1,map_row=244,
                     candidate_return=p['existing_port']['return_position'])]
    assert not r.source_review(p,root)['sites'][0]['reciprocal_table_records']
