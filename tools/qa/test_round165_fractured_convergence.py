"""Exact map delta, original art preservation and all saved bridge states."""
from round_anchor import anchored
from pathlib import Path
import sys, subprocess, json, re, io
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
import statepack as sp
BASE='1258e2bf14'
P='games/tbs/src/map/fab_rift_fractured/'
R=json.loads((ROOT/'docs/ashfall-round165-fractured-convergence.json').read_text())

def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT)

@anchored("9e8b3076708187cc07e0f1187816f5d138ad424b")
def test_exact_grid_delta():
    s=m.Source.get('fab_rift_fractured'); before=m.viewer.grid(old(P+'map.txt').decode())[1]
    patch={128*r['y']+r['x']:r['metatile'] for r in R['patch']}
    assert len(patch)==57
    for i,(a,b) in enumerate(zip(before,s.d['cells'])):
        assert a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000
        assert b==((patch[i],0,0) if i in patch else a)
        if i in patch:assert a==(9,0,0)
    for name in ('map.s','shapes.tsv','tiles_a.png','tiles_c.png','tiles_d.png'):
        assert (ROOT/(P+name)).read_bytes()==old(P+name)
    for name in ('umbral_rift.c','rift_fractured_strips.inc'):
        p='games/tbs/src/scene/'+name;assert (ROOT/p).read_bytes()==old(p)

def test_append_only_art_budget():
    s=m.Source.get('fab_rift_fractured'); before=m.viewer.table(old(P+'metatiles.tsv').decode(),['u16']*4)
    assert s.d['mt'][:len(before)]==before
    assert len(s.d['mt'])==R['new_metatiles']
    p=Image.open(io.BytesIO(old(P+'palette.png'))).convert('RGB'); q=Image.open(ROOT/(P+'palette.png')).convert('RGB')
    assert list(p.getdata())[:12*16]==list(q.getdata())[:12*16]
    p=Image.open(io.BytesIO(old(P+'tiles_b.png')));q=Image.open(ROOT/(P+'tiles_b.png'))
    # All old character slots including the original tail are preserved.
    for i in range(R['old_tiles']-512):
        x,y=i%32*8,i//32*8; r=(x,y,x+8,y+8)
        assert p.crop(r).tobytes()==q.crop(r).tobytes()
    assert R['budget']['tiles']<=1024 and R['budget']['palette_rows']<=14
    assert R['budget']['unresolved_tile_words']==R['budget']['animated_tiles']==0

@anchored("aa417a1bdc7259512440142dd8614f62c5b58348")
def test_bridge_states_preserve_art_delta_and_original_collision():
    s=m.Source.get('fab_rift_fractured'); w,h=s.W,s.H; before=m.viewer.grid(old(P+'map.txt').decode())[1]
    old_layers=[[before[(oy+y)*128+ox+x] for y in range(h) for x in range(w)] for ox,oy in s.offs]
    new_layers=[[s.cell(l,x,y) for y in range(h) for x in range(w)] for l in range(3)]
    spare={(x,y):s.d['cells'][y*128+x] for y in range(2) for x in range(88,128)}
    assert all(v==before[y*128+x] for (x,y),v in spare.items())
    body=(ROOT/'games/tbs/src/scene/rift_fractured_strips.inc').read_text()
    strips=[[tuple(map(int,t)) for t in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}',body.split('sFractured'+side+'Bridge[] = {',1)[1].split('};',1)[0])] for side in ('West','East')]
    patch={(r['x'],r['y']):r['metatile'] for r in R['patch']}
    for order in (strips,strips[::-1]):
        for a,b in zip(sp.replay(old_layers,spare,order,w,h),sp.replay(new_layers,spare,order,w,h)):
            assert a.keys()==b.keys()
            for k,v in a.items():assert b[k]==((patch[k],0,0) if k in patch else v)
