"""Regression fixtures: separate components, perimeter, and authored prop contracts."""
from types import SimpleNamespace
import pytest
import mapfab
import assetforge
import sim


def fixture(monkeypatch, split=False, opening=False, actor=(2,2)):
    w,h=7,5
    walls={(x,y) for y in range(h) for x in range(w) if x in (0,w-1) or y in (0,h-1)}-{(0,2)}
    if split: walls.update((3,y) for y in range(1,4))
    if opening: walls.remove((6,2))
    cells=[(0,255 if (x,y) in walls else 1 if (x,y)==(0,2) else 0,0) for y in range(h) for x in range(w)]
    class Map:
        def __init__(self,*args): pass
        def in_bounds(self,x,y): return 0<=x<w and 0<=y<h
        def cell(self,x,y): return {'behavior':cells[y*w+x][1]}
        def kind(self,c): return 'blocked' if c['behavior']==255 else 'event' if c['behavior']==1 else 'walkable'
    monkeypatch.setattr(mapfab,'FabMap',Map)
    monkeypatch.setattr(sim,'edge',lambda m,x,y,d,*a: (x+sim.CARD[d][1],y+sim.CARD[d][2]) not in walls)
    return SimpleNamespace(m=SimpleNamespace(W=w,H=h,layers=[cells]),spec=dict(entrances=[dict(id=1,x=1,y=2),dict(id=2,x=5,y=2)],npcs=[dict(x=actor[0],y=actor[1])]))


def contract(b):
    b.spec['settlement_review']=dict(entry_id=1,edge_exits=[dict(cell=[0,2],id=1)])


def test_single_gate_exposes_disconnected_door(monkeypatch):
    b=fixture(monkeypatch,split=True)
    assert mapfab.reachability(b)['status']=='passed'
    contract(b);r=mapfab.reachability(b)
    assert r['status']=='failed' and r['settlement']['unreachable_entrances']==[2]


def test_perimeter_and_actor(monkeypatch):
    b=fixture(monkeypatch,opening=True,actor=(2,0));contract(b)
    r=mapfab.reachability(b)
    assert r['status']=='failed' and r['settlement']['undeclared_open_edges']==[(6,2)]
    assert r['settlement']['invalid_actor_anchors'][0]['cell']==[2,0]


def test_connected_settlement_and_composition(monkeypatch):
    b=fixture(monkeypatch);contract(b)
    assert mapfab.reachability(b)['status']=='passed'
    b.spec['settlement_review']['max_open_square']=2
    assert mapfab.settlement_composition(b)['status']=='review-required'


def test_prop_rejects_bad_footprints():
    for cells,over in [([(0,0)],[(0,0)]), ([(1,0)],[]), ([(0,-1)],[])]:
        with pytest.raises(mapfab.FabError):
            assetforge.footprint(dict(w=1,h=1,cells=cells,overhead=over))


def test_reviewed_prop_coverage(monkeypatch):
    src=SimpleNamespace(W=3,H=3,cell=lambda li,x,y:(1 if li==1 and (x,y)==(1,0) else 0,0,0),transparent=lambda li,i:i==0)
    monkeypatch.setattr(mapfab.Source,'get',lambda ref:src)
    monkeypatch.setattr(assetforge.hb,'walkable',lambda src,x,y:(x,y)!=(1,1))
    p=dict(w=1,h=2,source='fake',origin=(1,0),cells=[(0,1)],overhead=[(0,0)],reviewed_art=[(1,0,0)])
    assert assetforge.footprint(p)==({(0,1)},{(0,0)})
    with pytest.raises(mapfab.FabError): assetforge.footprint(dict(p,reviewed_art=[]))
    with pytest.raises(mapfab.FabError): assetforge.footprint(dict(p,overhead=[]))


def test_inland_town_does_not_emit_outside_actor():
    import townforge,json
    from pathlib import Path
    p=Path(townforge.__file__).parent/'specs/town_village_demo.json'
    town=json.loads(p.read_text());spec=townforge.Plan(town).build().exterior_spec()
    assert all(0<=n['x']<spec['size'][0] and 0<=n['y']<spec['size'][1] for n in spec['npcs'])


def test_perimeter_is_not_interior_density(monkeypatch):
    b=fixture(monkeypatch);contract(b)
    b.spec['settlement_review'].update(min_occupied_share=0.2,min_interior_occupied_share=0.2)
    r=mapfab.settlement_composition(b)
    assert r['occupied_share']>0.2 and r['interior_occupied_share']==0
    assert [f['metric'] for f in r['flags']]==['min_interior_occupied_share']
