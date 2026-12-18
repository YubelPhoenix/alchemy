"""Round161 ritual clues: source checks, not emulator acceptance."""
import subprocess
import mapfab
import forbidden_progress as fp
from pathlib import Path
ROOT=mapfab.ROOT
BASE='4d6bc16188ad41de0fa872301d85cf5737ca53bd'
MAP=ROOT/mapfab.MAPDIR/fp.REF

from round_anchor import anchored
@anchored("ffaed7ba788c95bcb4ada7f1bd0d7bb049c0fef8")
def test_exact_scope():
    s=mapfab.Source.get(fp.REF); assert not s.d['issues']
    original=subprocess.check_output(['git','show',f'{BASE}:{MAP.relative_to(ROOT)}/map.txt'],cwd=ROOT,text=True).splitlines()[1:]
    old=[r.split() for r in original];new=[r.split() for r in (MAP/'map.txt').read_text().splitlines()[1:]]
    changed={(x,y) for y in range(len(old)) for x in range(len(old[y])) if old[y][x]!=new[y][x]}
    allowed={(x+i,y) for x,y in fp.PLAQUES for i in (-1,0,1)}|set(fp.MARKERS)|{(x,0) for x in range(96,104)}
    assert changed<=allowed
    assert all(old[y][x].split(':')[1:]==new[y][x].split(':')[1:] for x,y in changed)
    for i,(x,y) in enumerate(fp.PLAQUES):
        a,b=fp.PLAQUES[(i+2)%4];assert new[y][x-1:x+2]==old[b][a-1:a+2]
    assert len(s.d['mt'])==184 and max(w>>12 for r in s.d['mt'] for w in r)==12
    assert max(w&1023 for r in s.d['mt'] for w in r)==459
    for n in ('tiles_a.png','tiles_b.png','map.s'):
        assert (MAP/n).read_bytes()==subprocess.check_output(['git','show',f'{BASE}:{MAP.relative_to(ROOT)}/{n}'],cwd=ROOT)

def test_independent_lamp_templates():
    s=mapfab.Source.get(fp.REF);c=s.d['cells']
    for i,((x,y),(px,py)) in enumerate(zip(fp.MARKERS,fp.PLAQUES)):
        off,on=c[100+i],c[96+i]
        assert off==s.cell(0,x,y)==s.cell(0,px,py)
        assert off[1:]==on[1:]==(255,0)
        assert [v&4095 for v in s.d['mt'][off[0]&4095]]==[v&4095 for v in s.d['mt'][on[0]&4095]]
        assert all(w>>12==9+i for w in s.d['mt'][on[0]&4095])
    assert all(not(ox<=x<ox+s.W and oy<=0<oy+s.H) for ox,oy in s.offs for x in range(96,104))
