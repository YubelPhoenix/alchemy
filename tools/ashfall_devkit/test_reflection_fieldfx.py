import json
from pathlib import Path
from PIL import Image
from atmosphere import reflection, fieldfx
import atmosphereforge as base
import pytest

SPEC=Path(__file__).parent/'map_factory/specs'

def plan(name):return json.loads((SPEC/name).read_text())

def test_reflection_receiver_source_mask(tmp_path):
    p=plan('caer_vareth_reflection.json');s,m,tiles=reflection.water_mask(p)
    assert s.row==280 and m.size==(80,56)
    assert sum(v!=0 for v in m.getdata())==1557
    assert set(tiles)<=set(s.d['animationInventory']['destinationTiles'])
    assert m.getpixel((0,0))==0
    report=reflection.author(p,tmp_path/'mask');assert len(report['full_8px_receivers'])==12
    assert report['status']=='detached_receiver_mask_only'

def test_reflection_rejects_nonanimated_tiles_and_bounds():
    p=plan('caer_vareth_reflection.json');p['animated_tiles']=[9999]
    with pytest.raises(ValueError,match='animation destination'):reflection.water_mask(p)
    p=plan('caer_vareth_reflection.json');p['rect']=[-1,0,5,5]
    with pytest.raises(ValueError,match='bounds'):reflection.water_mask(p)

def test_clip_flips_and_preserves_receiver_boundary():
    s=Image.new('RGBA',(2,2),(0,0,0,0));s.putpixel((0,0),(255,0,0,255));s.putpixel((1,1),(0,0,255,255));m=Image.new('L',(4,4));m.putpixel((1,2),255)
    o=reflection.clip_reflection(s,m,(1,1));assert o.getpixel((1,2))==(255,0,0,255);assert o.getpixel((2,1))[3]==0

def test_sand_mask_exact_installed_header(tmp_path):
    p=plan('observatory_footprints.json');r=fieldfx.author(p,tmp_path/'sand');assert r['eligible_cells']==70
    assert (tmp_path/'sand/observatory_footprint_sand.inc').read_bytes()==(base.m.ROOT/'games/tbs/src/scene/observatory_footprint_sand.inc').read_bytes()
    s=base.m.Source.get(p['map']);assert r['rows'][32]&(1<<18);assert not r['rows'][18];assert not r['rows'][30]&(1<<12)
    for y,row in enumerate(r['rows']):
        for x in range(s.W):
            if row>>x&1:assert s.cell(0,x,y)[1:]==(0,0) and s.cell(0,x,y)[0]&4095 in p['sand_metatiles']


def test_guaranteed_receiver_rejects_occluding_variant():
    assert reflection.guaranteed_water([(False,[0,0]),(True,[1,2])])
    assert not reflection.guaranteed_water([(False,[0,4]),(True,[1,2])])
    assert not reflection.guaranteed_water([(True,[1,0])])
    assert reflection.guaranteed_water([(True,[1,0]),(True,[2,2])])


def test_stable_receiver_mask_is_conservative():
    p=plan('caer_vareth_reflection.json');_,initial,_=reflection.water_mask(p);m,r=reflection.stable_water_mask(p)
    assert r['channels']==6 and r['destination_tiles']==33 and r['frame_tile_variants']==122
    assert r['visible_pixels']==1532 and all(not a or b for a,b in zip(m.getdata(),initial.getdata()))


def test_dust_authoring_exact_and_capacity_guard(tmp_path):
    p=plan('observatory_dust.json');r=fieldfx.author(p,tmp_path/'dust');assert r['eligible_cells']==70
    assert r['dust']['maximum_live']==1 and r['dust']['minimum_free_actors']==8
    assert (tmp_path/'dust/observatory_dust.inc').read_bytes()==(base.m.ROOT/'games/tbs/src/scene/observatory_dust.inc').read_bytes()
    p['dust']['maximum_live']=2
    with pytest.raises(ValueError,match='unsafe dust budget'):fieldfx.author(p,tmp_path/'bad')
    p=plan('observatory_dust.json');p['dust']['cadence_frames']=12
    with pytest.raises(ValueError,match='power of two'):fieldfx.author(p,tmp_path/'bad-cadence')
