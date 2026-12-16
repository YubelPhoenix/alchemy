"""Assetforge native overlay discovery and height-safe outdoor placement."""
import copy
import json
from pathlib import Path
import pytest
import assetforge as af
import mapfab as mf
import sim

ROOT=Path(af.__file__).resolve().parents[3]
E=ROOT/'docs/round275-evidence'

@pytest.fixture(scope='module')
def spec():
    return json.loads((E/'Fixture-Spec.json').read_text())

@pytest.fixture(scope='module')
def palm(spec):
    return spec['sections'][-1]['ops'][0]['props'][0]

@pytest.fixture(scope='module')
def built(spec):
    original=copy.deepcopy(spec); original['sections'].pop()
    b=mf.Builder(original); b.build()
    c=mf.Builder(spec); c.build()
    return b,c


def test_native_pixel_discovery():
    r=af.discover_overlay('map_119',(13,9))
    assert r['rect']==[12,7,3,4] and len(r['cells'])==8
    assert r['status']=='review-required' and not r['touches_map_edge']
    with pytest.raises(mf.FabError,match='ambiguous large'):
        af.discover_overlay('map_119',(13,9),max_cells=2)


def test_explicit_footprint_and_review_fingerprint(palm):
    r=af.verify_outdoor(palm)
    assert len(r['art'])==8 and r['solid']==[(1,3)] and r['native_collision_differs']
    bad=copy.deepcopy(palm);bad['overhead'].pop()
    with pytest.raises(mf.FabError,match='cover all upper art'):
        af.verify_outdoor(bad)
    bad=copy.deepcopy(palm);bad['cells'].append(bad['overhead'].pop())
    with pytest.raises(mf.FabError,match='matching reviewed donor'):
        af.verify_outdoor(bad)
    bad=copy.deepcopy(palm);bad.pop('reviewed_outdoor')
    with pytest.raises(mf.FabError,match='matching reviewed donor'):
        af.verify_outdoor(bad)


def test_projected_art_preserves_recipient_collision_and_routes(built,spec):
    b,c=built; records=c.outdoor_furnishing; assert len(records)==6
    solid={(x+dx,y+dy) for r in records for x,y in [r['at']] for dx,dy in r['solid']}
    for r in records:
        x,y=r['at'];assert r['screen_at']==[x,y-r['elevation']//2]
        for li,dx,dy in r['art']:
            j=(y+dy-r['elevation']//2)*c.m.W+x+dx
            assert c.m.layers[li][j][0]!=c.fill[li][0]
    for y in range(b.m.H):
        for x in range(b.m.W):
            i=y*b.m.W+x;old=b.m.layers[0][i];new=c.m.layers[0][i]
            assert b.tables.shapes[old[2]]==c.tables.shapes[new[2]]
            assert new[1]==(255 if (x,y) in solid else old[1])
    start=(spec['entrances'][0]['x'],spec['entrances'][0]['y'])
    before,_=sim.reach(mf.FabMap(b),[start]);after,_=sim.reach(mf.FabMap(c),[start])
    assert before-after==solid and not after-before
    assert all((n['x'],n['y']) in after for n in spec['entrances']+spec['npcs'])
    assert set(map(tuple,spec['settlement_review']['required_walk_cells']))<=after


def test_impossible_zone_does_not_stamp_partial_grid(built,palm):
    b,_=built; layers=[list(x) for x in b.m.layers]; occ=list(b.m.solid)
    with pytest.raises(mf.FabError,match='fits 0/1'):
        af.furnish_outdoor(b,[palm],(1,26,10,10),4,1)
    assert b.m.layers==layers and b.m.solid==occ
    with pytest.raises(mf.FabError,match='fits'):
        af.furnish_outdoor(b,[palm],(1,3,42,19),4,64)
    assert b.m.layers==layers and b.m.solid==occ


def test_geometry_cannot_overwrite_furnishing(spec):
    s=copy.deepcopy(spec);s['sections'][-1]['ops'].append(dict(op='fill',terrain='grass'))
    with pytest.raises(mf.FabError,match='must follow all geometry'):
        mf.validate(s)
