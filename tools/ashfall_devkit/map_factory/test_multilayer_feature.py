"""Exact per-tile palette and complete multilayer feature regression."""
import copy
import json
from pathlib import Path
import pytest
import assetforge as af
import composite
import mapfab as mf
import environment_landscape as el

BASE=mf.ROOT/'docs/round320-evidence/Landscape-Spec.json'

@pytest.fixture(scope='module')
def benchmark():
    s=json.loads(BASE.read_text());a=mf.Builder(s);a.build()
    r=af.multilayer_review('map_119',[21,9,3,3],[22,10],4)
    plan=dict(schema=1,name='stall',base={},seeds=[321],section_id='multilayer_market',clusters=[],palette_strategy='tile_exact',multilayer_features=[dict(source=r['source'],source_rect=r['rect'],seed=r['seed'],source_elevation=r['elevation'],at=[16,11],surfaces=['grass','cobble'],reviewed_sha256=r['sha256'],max_edge_excess=22)])
    el.contract(plan,s); spec=el.recipe(s,plan,321);b=mf.Builder(spec);b.build()
    return s,a,plan,spec,b


def test_exact_palette_repack_preserves_render(benchmark):
    s,a,_,_,_=benchmark;s=dict(s,palette_strategy='tile_exact');b=mf.Builder(s);b.build()
    assert a.comp.report()['palette_rows']==14 and b.comp.report()['palette_rows']==13
    assert b.comp.report()['palette_capacity']['max_channel_error']==0
    assert mf.render(a).tobytes()==mf.render(b).tobytes()
    assert all(el.layer_image(a,i).tobytes()==el.layer_image(b,i).tobytes() for i in range(3))
    assert a.m.solid==b.m.solid and a.m.reserved==b.m.reserved
    assert el.reachable(a)==el.reachable(b)


def test_complete_native_feature_and_topology(benchmark):
    _,a,p,_,b=benchmark;r=el.verify(a,b,p,el.reachable(a),el.ground_pixels(a));f=r['multilayer_features'][0]
    assert f['actual_layer_sha256']==f['layer_sha256'] and r['new_solid_cells']==5
    assert r['reachable_before']==811 and r['reachable_after']==806
    assert r['ground_patch_review']['unplanned_ground_pixel_changes']==0 and r['unplanned_upper_pixel_changes']==0
    assert b.comp.report()['palette_rows']==13 and b.comp.report()['palette_capacity']['max_channel_error']==0


def test_native_seam_refusal(benchmark):
    _,a,p,_,b=benchmark;p=copy.deepcopy(p);p['multilayer_features'][0]['max_edge_excess']=4
    with pytest.raises(ValueError,match='feature seam excess'):el.feature_verification(a,b,p)


def test_grove_refusal_remains():
    with pytest.raises(mf.FabError):af.multilayer_review('map_119',[32,20,5,4],[33,21],-4)


def test_stale_review_and_occupied_destination(benchmark):
    _,_,_,s,_=benchmark;s=copy.deepcopy(s);op=s['sections'][-1]['ops'][0];op['reviewed_sha256']='bad'
    with pytest.raises(mf.FabError,match='stale donor'):mf.Builder(s).build()
    op['reviewed_sha256']=af.multilayer_review('map_119',[21,9,3,3],[22,10],4)['sha256'];op['at']=[1,1]
    with pytest.raises(mf.FabError,match='blocked approach'):mf.Builder(s).build()


def test_invalid_exact_strategy_and_later_overwrite(benchmark):
    _,_,_,s,_=benchmark
    for bad in (dict(s,palette_strategy='wrong'),dict(s,locked=[[1,1,1,1]]),dict(s,resource_budget={'max_channel_error':8})):
        with pytest.raises(mf.FabError,match='tile_exact'):mf.validate(bad)
    bad=copy.deepcopy(s);bad['sections'][-1]['ops'].append(dict(op='ground_patch'))
    with pytest.raises(mf.FabError,match='must follow other furnishing'):mf.validate(bad)
    with pytest.raises(composite.LimitError,match='fresh'):composite.Composite(Path('/tmp'),tile_exact=True)


def test_exact_packing_refuses_impossible_sets():
    c=composite.Composite(tile_exact=True)
    c.vrow_rgb=[[(0,0,0)]+[(r*8,i*8,0) for i in range(1,16)] for r in range(15)]
    c.vrow_used=[set(range(1,16)) for _ in range(15)]
    assert c._pack(0) is None and c._pack(8) is None
    with pytest.raises(composite.LimitError,match='bounded exact'):c.finalize()


def test_animation_frames_retain_exact_colours():
    src=mf.Source.get('map_119');d=src.d;animated=set(d['animationInventory']['destinationTiles']);c=composite.Composite(tile_exact=True)
    found=False
    for li in range(3):
        base=d['header'][7+li]*512
        for y in range(src.H):
            for x in range(src.W):
                row=tuple(d['mt'][src.cell(li,x,y)[0]&4095])
                if any(base+(e&1023)-512 in animated and e>>12<14 for e in row):
                    c.translate(src,li,row);found=bool(c.anim_use)
                    if found:break
            if found:break
        if found:break
    assert found
    assert c.anim_script()
    for (ref,dest,v),ti in c.anim_use.items():
        bank,_=c.vtile_final[ti]
        for frame in c._anim[ref]['frames'][dest]:
            assert all(i==0 or c.vrow_rgb[v][i] in c.rows[bank][1:] for i in frame)
    assert c.palette_capacity()['max_channel_error']==0
