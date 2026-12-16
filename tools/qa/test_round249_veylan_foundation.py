"""Round249: visual foundation finish and exactly three terrace-height corrections."""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
BASE='edbd35f7e3'
REL=Path('games/tbs/src/map/fab_port_veylan')
def old(name):
    return subprocess.check_output(['git','show',f'{BASE}:{REL/name}'],cwd=ROOT)
def new(name):
    return (ROOT/REL/name).read_bytes()

def test_exact_physical_scope():
    v=mapfab.viewer
    _,a,_=v.grid(old('map.txt').decode());_,b,_=v.grid(new('map.txt').decode())
    assert len(a)==len(b)==16384
    assert old('shapes.tsv')==new('shapes.tsv')
    assert all(x[1]==y[1] for x,y in zip(a,b))
    expected={(13,24),(14,24),(17,24)}
    assert {(i%128,i//128) for i,(x,y) in enumerate(zip(a,b)) if x[2]!=y[2]}==expected
    shapes=v.table(new('shapes.tsv').decode(),['u8']*4)
    for x,y in expected:
        i=y*128+x
        assert shapes[a[i][2]]==[0,8,0,0] and shapes[b[i][2]]==[0,4,0,0]
    src=mapfab.Source.get('fab_port_veylan')
    for layer in src.d['layers']:
        ox,oy=layer[0]//2,layer[1]//2
        for y in range(30):
            for x in range(24,36):
                i=(oy+y)*128+ox+x
                assert a[i]==b[i]
    # Roof/foreground plane not changed; nothing new obscures actor paths.
    layer=src.d['layers'][2];ox,oy=layer[0]//2,layer[1]//2
    assert all(a[(oy+y)*128+ox+x]==b[(oy+y)*128+ox+x] for y in range(30) for x in range(36))
    assert all(old(n)==new(n) for n in ('map.s','palette.png','tiles_a.png','tiles_c.png','tiles_d.png','tileset_anims.tsv'))

def test_metatile_prefix():
    v=mapfab.viewer
    a=v.table(old('metatiles.tsv').decode(),['u16']*4);b=v.table(new('metatiles.tsv').decode(),['u16']*4)
    assert len(a)==468 and len(b)==474 and b[:len(a)]==a
