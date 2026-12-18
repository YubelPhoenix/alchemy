"""R253: contiguous ground-only donor patches retain physics and reservations."""
import io
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
REL = Path('games/tbs/src/map/fab_port_veylan')
BASE = '2ac0e31be2'

def old(name):
    return subprocess.check_output(['git','show',f'{BASE}:{REL/name}'],cwd=ROOT)

def new(name):
    return (ROOT/REL/name).read_bytes()

def test_scope():
    _,a,_=mapfab.viewer.grid(old('map.txt').decode());_,b,_=mapfab.viewer.grid(new('map.txt').decode())
    assert len(a)==len(b)==16384 and all(x[1:]==y[1:] for x,y in zip(a,b))
    changed={(i%128,i//128) for i,(x,y) in enumerate(zip(a,b)) if x!=y}
    allowed={(x,y) for x in range(1,7) for y in range(13,18)}|{(x,y) for x in range(21,24) for y in range(21,24)}
    assert len(changed)==29 and changed<=allowed

def test_donor_resources_unchanged():
    for name in ('map.s','shapes.tsv','palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png','tileset_anims.tsv'):
        assert old(name)==new(name),name
    a=mapfab.viewer.table(old('metatiles.tsv').decode(),['u16']*4);b=mapfab.viewer.table(new('metatiles.tsv').decode(),['u16']*4)
    assert len(a)==481 and len(b)==493 and b[:len(a)]==a
