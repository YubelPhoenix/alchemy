"""Round250: freight court's explicit obstacle footprints and reserved coastline."""
import io
import subprocess
import sys
from pathlib import Path
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
BASE='c6076dfdf9'
REL=Path('games/tbs/src/map/fab_port_veylan')

def old(name):
    return subprocess.check_output(['git','show',f'{BASE}:{REL/name}'],cwd=ROOT)

def new(name):
    return (ROOT/REL/name).read_bytes()


def test_freight_physics_scope():
    v=mapfab.viewer
    _,a,_=v.grid(old('map.txt').decode());_,b,_=v.grid(new('map.txt').decode())
    assert len(a)==len(b)==16384
    assert old('shapes.tsv')==new('shapes.tsv')
    expected={(15,14),(16,14),(15,15),(16,15),(21,18),(22,18),(21,19),(22,19),(14,20)}
    assert {(i%128,i//128) for i,(x,y) in enumerate(zip(a,b)) if x[1]!=y[1]}==expected
    for x,y in expected:
        i=y*128+x
        assert a[i][1]==0 and list(b[i][1:])==[255,0]
    src=mapfab.Source.get('fab_port_veylan')
    for layer in src.d['layers']:
        ox,oy=layer[0]//2,layer[1]//2
        for y in range(30):
            for x in range(24,36):
                i=(oy+y)*128+ox+x
                assert a[i]==b[i]
    # All other physical shape changes belong only to the replaced pot column's art planes.
    offsets=[(layer[0]//2,layer[1]//2) for layer in src.d['layers']]
    upper={(offsets[1][0]+22,offsets[1][1]+y) for y in (18,19)}|{(offsets[2][0]+22,offsets[2][1]+19)}
    assert {(i%128,i//128) for i,(x,y) in enumerate(zip(a,b)) if x[2]!=y[2]}==expected-{(14,20)}|upper
    assert all(old(n)==new(n) for n in ('map.s','tiles_c.png','tiles_d.png','tileset_anims.tsv'))


def test_palette_and_animation_safety():
    v=mapfab.viewer
    a=v.table(old('metatiles.tsv').decode(),['u16']*4);b=v.table(new('metatiles.tsv').decode(),['u16']*4)
    assert len(a)==474 and len(b)==481 and b[:len(a)]==a
    op=Image.open(io.BytesIO(old('palette.png'))).getpalette();np=Image.open(io.BytesIO(new('palette.png'))).getpalette()
    changed={i//48 for i in range(len(op)) if op[i]!=np[i]}
    assert changed=={5}
    destinations=set()
    for l in new('tileset_anims.tsv').decode().splitlines():
        r=l.split('\t')
        if r[0]=='frame':destinations.update(range(int(r[3],0),int(r[3],0)+int(r[2],0)))
    assert not any(w>>12 in changed and (w&1023) in destinations for row in b for w in row)
