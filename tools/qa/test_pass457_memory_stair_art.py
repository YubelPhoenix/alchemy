"""Preserve all packed layers and mechanics while exposing the Memory Room stairs."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]
def test_memory_grid_visual_only():
    p='games/tbs/src/map/map_183/map.txt'
    old=subprocess.check_output(['git','show','16d8766e5e:'+p],cwd=ROOT,text=True).splitlines()
    new=(ROOT/p).read_text().splitlines()
    assert len(old)==len(new)==129 and old[0]==new[0]
    changed=set()
    for y,(a,b) in enumerate(zip(old[1:],new[1:])):
        a,b=a.split(),b.split(); assert len(a)==len(b)==128
        for x,(u,v) in enumerate(zip(a,b)):
            if u!=v:
                assert u.split(':')[1:]==v.split(':')[1:]
                assert int(u.split(':')[0],16)&0xf000==int(v.split(':')[0],16)&0xf000
                changed.add((x,y))
    assert changed=={(x,y) for x in range(22,27) for y in range(2,6)}
