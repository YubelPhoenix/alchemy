"""Organic layout and native donor contracts; no playable source mutations."""
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
import townforge as tf
import mapfab as mf
import assetforge as af
import forge_qa


def town():
    t=json.loads((Path(tf.__file__).parent/'specs/town_village_demo.json').read_text())
    t['layout']='organic';t['vegetation']=0.9
    for d in t['districts']: d['count']=4
    return t


def test_organic_lots_reachable_distinct_and_reproducible():
    t=town();p=tf.Plan(t).build();s=p.exterior_spec()
    assert s==tf.Plan(t).build().exterior_spec()
    assert s['sections']!=tf.Plan(t,seed=12).build().exterior_spec()['sections']
    assert len(p.doors)==8 and len({d['y'] for d in p.doors})>=6
    r=forge_qa.qa_spec(s)['checks']
    assert r['entrances']['status']=='passed' and r['incomplete_buildings']['status']=='passed'
    assert not r['reachability']['settlement']['invalid_actor_anchors']
    assert r['reachability']['status']=='failed'  # no authored physical boundary
    assert r['settlement_composition']['status']=='review-required'


def test_organic_rejects_unsupported_and_overfull_requests():
    t=town();t['terrace']={'height':4}
    with pytest.raises(mf.FabError,match='flat inland'): tf.Plan(t).build()
    t=town();t['districts'][0]['count']=13
    with pytest.raises(mf.FabError,match='building count'): tf.Plan(t).build()
    t=town();t['size']=[24,24];t['districts'][0]['count']=12
    with pytest.raises(mf.FabError,match='cannot fit'): tf.Plan(t).build()


def test_whole_prefab_refuses_crop_and_reserved_overlap():
    s=tf.Plan(town()).build().exterior_spec()
    op=next(o for o in s['sections'][0]['ops'] if o.get('whole_prefab'))
    b=mf.Builder(s);sec=s['sections'][0]
    with pytest.raises(mf.FabError,match='clipped'):
        b.op_place(sec,(0,0,44,34),0,dict(op,at=[43,33]),None)
    x,y=op['at'];b.m.reserved[y*b.m.W+x]=True
    with pytest.raises(mf.FabError,match='overlaps'):
        b.op_place(sec,(0,0,44,34),0,op,None)


def palm(x,y,w,h):
    src=mf.Source.get('map_119')
    blocked={(a,b) for a in range(w) for b in range(h) if not af.hb.walkable(src,x+a,y+b)}
    visible={(a,b) for a in range(w) for b in range(h) if any(not src.transparent(li,src.cell(li,x+a,y+b)[0]&4095) for li in (1,2))}
    return dict(source='map_119',origin=(x,y),w=w,h=h,cells=sorted(blocked),overhead=sorted(visible-blocked))


def test_native_palm_contacts_and_review_contract():
    clipped=palm(13,8,2,3);full=palm(12,7,3,4)
    rc=af.donor_review(clipped);rf=af.donor_review(full)
    assert len(rc['edge_contacts'])==3 and not rf['edge_contacts']
    with pytest.raises(mf.FabError,match='reviewed donor'): af.verify_donor(full)
    with pytest.raises(mf.FabError,match='edge contacts'): af.verify_donor(dict(clipped,reviewed_donor=dict(sha256=rc['sha256'],edge_contacts=[])))
    accepted=dict(full,reviewed_donor=dict(sha256=rf['sha256'],edge_contacts=[]))
    assert af.verify_donor(accepted)['footprint_matches']
    with pytest.raises(mf.FabError,match='source/art changed'):
        af.verify_donor(dict(accepted,reviewed_donor=dict(sha256='stale',edge_contacts=[])))


def test_protected_furnish_respects_existing_layers_and_reserved_cells(monkeypatch):
    w=h=7;floor={(x,y) for x in range(w) for y in range(h)}
    layers=[[(0,0,0)]*(w*h) for _ in range(3)]
    reserved=[False]*(w*h);reserved[3*w+3]=True
    layers[1][2*w+2]=(1,0,0)
    m=SimpleNamespace(W=w,H=h,layers=layers,reserved=reserved,solid=[False]*(w*h),inside=lambda x,y:0<=x<w and 0<=y<h)
    b=SimpleNamespace(m=m,fill=[(0,0,0)]*3);stamps=[]
    monkeypatch.setattr(af,'_stamp',lambda b,p,o,x,y,owner:stamps.append((x,y)))
    prop=dict(w=1,h=1,cells=[(0,0)],overhead=[],source='mock',origin=(0,0))
    placed,_=af.furnish(b,[prop],floor,count=3,seed=4,protect_existing=True)
    assert placed and stamps
    assert all(max(abs(x-a),abs(y-b))>1 for x,y in stamps for a,b in [(2,2),(3,3)])
    with pytest.raises(mf.FabError,match='outside map'):
        af.furnish(b,[prop],floor|{(-1,0)},count=1,protect_existing=True)
