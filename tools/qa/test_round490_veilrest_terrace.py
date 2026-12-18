"""Keep the new playable hillside, exit contract and shared assets intact."""
from collections import Counter
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import core,sim,mapfab
P='games/tbs/src/map/map_editor_veilrestexterior/'
BASE='1bf2d487bb108f7fa8743a73c2fab2d8b288412a'

def test_terrace_reach_and_closed_edges():
    m=core.Map(ROOT,'Field_EditorVeilrestExterior')
    s=mapfab.Source.get('map_editor_veilrestexterior')
    seen,_=sim.reach(m,[(16,28)],strict=True,dynamic_blocked=[(12,13),(23,12),(22,18),(13,24)])
    assert {(16,28),(17,12),(7,14),(6,22),(24,12),(25,22),(15,14),(19,16),(12,17)}<=seen
    assert sum(m.cell(x,y)['shape_def'][:2]==(0,4) for x,y in seen)>=85
    for y in range(s.H):
        for x in range(s.W):
            if x in (0,s.W-1) or y in (0,s.H-1):
                assert m.cell(x,y)['behavior']==(1 if (x,y) in {(15,29),(16,29),(17,29)} else 255)

def test_preserve_trigger_multiplicity_and_shared_art():
    s=mapfab.Source.get('map_editor_veilrestexterior')
    raw=subprocess.check_output(['git','show',BASE+':'+P+'map.txt'],cwd=ROOT,text=True).splitlines()
    rows=[r.split() for r in raw[1:]];ox,oy=s.offs[0]
    old=Counter(int(rows[y+oy][x+ox].split(':')[1],16) for y in range(s.H) for x in range(s.W))
    new=Counter(s.cell(0,x,y)[1] for y in range(s.H) for x in range(s.W))
    assert {k:v for k,v in old.items() if 1<=k<=239}=={k:v for k,v in new.items() if 1<=k<=239}
    for name in ('metatiles.tsv',):
        assert (ROOT/(P+name)).read_bytes()==subprocess.check_output(['git','show',BASE+':'+P+name],cwd=ROOT)
