"""Round248 local finish: preserve the entire physical grid except eight unintended banks."""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
BASE='b4665dab0a'
REL=Path('games/tbs/src/map/fab_port_veylan')
def old(name):
    return subprocess.check_output(['git','show',f'{BASE}:{REL/name}'],cwd=ROOT)
def new(name):
    return (ROOT/REL/name).read_bytes()

def test_physics_and_reserved_regions():
    v=mapfab.viewer
    _, a, _=v.grid(old('map.txt').decode()); _, b, _=v.grid(new('map.txt').decode())
    assert len(a)==len(b)==16384
    assert old('shapes.tsv')==new('shapes.tsv')
    assert all(x[1]==y[1] for x,y in zip(a,b))
    expected={(13,10),(14,10),(2,13),(3,13),(5,17),(6,17),(5,18),(6,18)}
    assert {(i%128,i//128) for i,(x,y) in enumerate(zip(a,b)) if x[2]!=y[2]}==expected
    shapes=v.table(new('shapes.tsv').decode(),['u8']*4)
    for x,y in expected:
        i=y*128+x
        assert shapes[a[i][2]]==[0,4,0,0] and shapes[b[i][2]]==[0,0,0,0]
    # Header's layer origins give separate horizontal windows of the grid.
    src=mapfab.Source.get('fab_port_veylan')
    for layer in src.d['layers']:
        ox,oy=layer[0]//2,layer[1]//2
        for x0,y0,w,h in ((24,0,12,30),(12,21,8,9)):
            for y in range(y0,y0+h):
                for x in range(x0,x0+w):
                    i=(oy+y)*128+ox+x
                    assert a[i]==b[i]
    assert all(old(n)==new(n) for n in ('map.s','palette.png','tiles_a.png','tiles_c.png','tiles_d.png','tileset_anims.tsv'))

def test_metatiles_append_only():
    v=mapfab.viewer
    a=v.table(old('metatiles.tsv').decode(),['u16']*4); b=v.table(new('metatiles.tsv').decode(),['u16']*4)
    assert len(a)==432 and len(b)==468 and a==b[:len(a)]
