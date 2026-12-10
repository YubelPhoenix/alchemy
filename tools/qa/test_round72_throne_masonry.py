"""Check every physical cell; Round 72 may change art only."""
from pathlib import Path
import subprocess, sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
BASE='12c24781a8'
MAP='games/tbs/src/map/map_180/'
def prior(name):
    return subprocess.check_output(['git','show',BASE+':'+MAP+name],cwd=ROOT)
def test_only_scoped_visual_cells():
    old=prior('map.txt').decode().splitlines()
    new=(ROOT/MAP/'map.txt').read_text().splitlines()
    assert old[0]==new[0] and len(old)==len(new)
    changed=set()
    allowed={(x,y) for ox,oy in ((16,6),(23,6),(13,18),(29,27)) for y in range(oy,oy+3) for x in range(ox,ox+2)}
    allowed|={(x+50,y) for x,y in allowed if (13<=x<=14 and 18<=y<=20) or (29<=x<=30 and 27<=y<=29)}
    allowed|={(x,y) for y in range(11,33) for x in (19,21)}|{(16,9),(24,9),(19,38),(20,38),(21,38)}
    for y,(a,b) in enumerate(zip(old[1:],new[1:])):
        a,b=a.split(),b.split();assert len(a)==len(b)
        for x,(c,d) in enumerate(zip(a,b)):
            if c==d:continue
            v,m,z=map(lambda n:int(n,16),c.split(':')); w,n,h=map(lambda n:int(n,16),d.split(':'))
            assert (v&0xf000,m,z)==(w&0xf000,n,h)
            changed.add((x,y))
    assert len(changed)==81 and changed<=allowed
    for name in ('metatiles.tsv','shapes.tsv','map.s','throne_tiles_a.png'):
        assert (ROOT/MAP/name).read_bytes()==prior(name)

def test_original_collision_and_aisle():
    s=mapfab.Source.get('map_180')
    assert s.offs==[(0,0),(0,45),(50,0)]
    for y in range(11,33):
        for x in (19,20,21):
            assert s.cell(0,x,y)==(0x40f1,0,0)
    for ox,oy in ((16,6),(23,6),(13,18),(29,27)):
        for y in range(oy,oy+3):
            for x in range(ox,ox+2):
                assert s.cell(0,x,y)[1:]==(255,0)
                assert s.cell(0,x,y)[0]&4095 not in range(259,265)
    assert {(x,y) for x in range(s.W) for y in range(s.H) if s.cell(0,x,y)[1]==1}=={(x,40) for x in range(18,23)}
