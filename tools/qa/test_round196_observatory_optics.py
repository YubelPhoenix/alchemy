"""Append-only Observatory decoration, no collision or statepack changes."""
import io,subprocess,sys
from PIL import Image
from test_pass295_continuity import ROOT
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
BASE='afff59fe12f1c60d47fb250d9a0d78f8c114885d'
AT196='cc3a6c249d2e7d27329de995d5e8163a5ac459bf'
MAP='games/tbs/src/map/fab_observatory_desert_hall/'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT)
def at196(p):return subprocess.check_output(['git','show',AT196+':'+p],cwd=ROOT)
def test_optics_append_only_and_exact_collision():
    p=MAP+'map.txt'; a=[r.split() for r in old(p).decode().splitlines()[1:]];b=[r.split() for r in at196(p).decode().splitlines()[1:]]
    assert len(a)==len(b) and all(len(r)==len(s) for r,s in zip(a,b))
    changed={(x,y) for y,(r,s) in enumerate(zip(a,b)) for x,(v,w) in enumerate(zip(r,s)) if v!=w}
    assert len(changed)==53 and all(0<=x<48 and 0<=y<32 for x,y in changed)
    assert all(v.split(':')[1:]==w.split(':')[1:] for r,s in zip(a,b) for v,w in zip(r,s))
    protected={(x,y) for a,b in ((7,13),(39,8),(39,25)) for x in range(a,a+3) for y in range(b,b+3)}|{(x,3) for x in range(16,20)}|{(8,4)}
    assert not changed&protected
    assert at196(MAP+'metatiles.tsv').startswith(old(MAP+'metatiles.tsv'))
    for p in ['map.s','palette.png','shapes.tsv','tiles_b.png','tiles_c.png','tiles_d.png']:assert at196(MAP+p)==old(MAP+p)
    a=Image.open(io.BytesIO(old(MAP+'tiles_a.png')));b=Image.open(io.BytesIO(at196(MAP+'tiles_a.png')))
    for k in range(273):
        x,y=k%32*8,k//32*8;assert a.crop((x,y,x+8,y+8)).tobytes()==b.crop((x,y,x+8,y+8)).tobytes()
    assert a.getpalette()==b.getpalette()
    s=mapfab.Source.get('fab_observatory_desert_hall');assert not s.d['issues'];assert max(v&1023 for r in s.d['mt'] for v in r)<512
    _,missing,_=mapfab.project().render_detailed(s.row);assert not missing

def test_unchanged_runtime_scope():
    actual=set(subprocess.check_output(['git','diff','--name-only',BASE,AT196,'--','games'],cwd=ROOT,text=True).splitlines())
    # Pin historical exact scope, rather than forbidding future legitimate improvements.
    assert actual=={MAP+p for p in ('map.txt','metatiles.tsv','tiles_a.png')}
