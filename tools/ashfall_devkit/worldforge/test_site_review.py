import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sites
from check import geography
from types import SimpleNamespace


def test_geography_rejects_unaligned_origin():
    c=dict(x=33,z=32,landmass=SimpleNamespace(cells=np.ones((1,1),bool)))
    assert 'aligned' in geography(np.zeros((10,10)),c,320,0)[0]


def test_stale_site_table_rejected_before_raster(tmp_path):
    p=tmp_path/sites.TABLE;p.parent.mkdir(parents=True);p.write_text('fixture')
    r=sites.review(dict(source_table_sha256='wrong'),tmp_path)
    assert r['status']=='failed' and not r['native_verified']
    assert r['problems']==['stale world table hash']


def test_site_requires_connected_return_and_unique_current_icon(tmp_path, monkeypatch):
    from PIL import Image
    table=tmp_path/sites.TABLE;table.parent.mkdir(parents=True);table.write_text('fixture')
    icon=tmp_path/'icon.png';Image.new('P',(32,32)).save(icon)
    class Terrain:
        def __init__(self,*args,**kwargs): pass
        def collision(self,x,z): return 1 if x==32 else 7
    monkeypatch.setattr(sites,'ExtendedTerrain',Terrain)
    a=dict(slug='a',scene='SceneA',entrance=1,world_icon_position=[12,12],candidate_return=[16,12],icon='icon.png',icon_sha256=sites.digest(icon))
    plan=dict(source_table_sha256=sites.digest(table),region=[0,0,64,64],existing_port=dict(return_position=[8,8]),sites=[a])
    assert sites.review(plan,tmp_path,clearance=0)['status']=='static_pass'
    b=dict(a,slug='b',scene='SceneB',world_icon_position=[20,20],candidate_return=[44,20])
    plan['sites'].append(b)
    r=sites.review(plan,tmp_path,clearance=0)
    assert r['status']=='failed'
    assert any('not on port walking component' in p for p in r['problems'])
    assert any('duplicate icon' in p for p in r['problems'])
