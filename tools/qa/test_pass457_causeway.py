"""Draft Causeway map contract: preserve the old central path and triggers."""
import sys, subprocess
from collections import deque
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory')]
import mapfab

RESONANCE_CELLS={(3,12):0x22,(11,9):0x23}
COURT_WALKS=({(x,y) for x in (1,2) for y in range(8,14)} | {(x,y) for x in (12,13,14) for y in range(8,15)})
NEW_WALKS={(3,11),(3,12),(3,13),(4,13),(5,13),(9,7),(10,7),(11,7),(11,8),(11,9),(11,10)}

def test_original_events_and_central_route_preserved():
    p='games/tbs/src/map/map_184/map.txt'
    old=mapfab.viewer.grid(subprocess.check_output(['git','show','2108e804a7:'+p],cwd=ROOT,text=True))[1]
    m=mapfab.Source.get('map_184')
    assert (m.W,m.H)==(16,18)
    cells=m.d['cells']
    assert len(cells)==len(old)
    assert all(a==b for a,b in zip(old,cells) if a[1] not in (0,255))
    assert all(m.cell(0,x,y)[1]==0 for y in range(5,16) for x in range(6,9))
    for y in range(5,16):
        for x in range(16):
            if 6<=x<=8 or (3<=x<=8 and 7<=y<=10) or (6<=x<=11 and 11<=y<=14) or (x,y) in NEW_WALKS | COURT_WALKS:continue
            assert m.cell(0,x,y)[1]==255,(x,y)
    seen={(7,16)};q=deque(seen)
    while q:
        x,y=q.popleft()
        for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
            n=(x+a,y+b)
            if n in seen or not (0<=n[0]<16 and 0<=n[1]<18):continue
            if m.cell(0,*n)[1] in (0, RESONANCE_CELLS.get(n,0)):seen.add(n);q.append(n)
    assert {(4,9),(10,13),(7,5)} | NEW_WALKS | COURT_WALKS <= seen
    assert all(m.cell(0,x,y)[1]==RESONANCE_CELLS.get((x,y),0) for x,y in NEW_WALKS | COURT_WALKS)
    assert {(x,y):m.cell(0,x,y)[1] for y in range(18) for x in range(16) if m.cell(0,x,y)[1] in (0x22,0x23)} == RESONANCE_CELLS
    assert all(m.cell(0,x,y)[1]==255 for x,y in [(0,y) for y in range(5,18)]+[(15,y) for y in range(5,18)])
    assert all(1<=x<=14 and 5<=y<=16 for x,y in seen)
    # The submerged pillars and surrounding void remain impassable.
    assert all(m.cell(0,x,y)[1]==255 for x,y in [(4,11),(5,11),(4,12),(5,12),(9,8),(10,8),(9,9),(10,9),(9,10),(10,10)])
    # Two decorative pillar flag words were already replaced in the prior Pass457 platforms.
    prior_pillars={10*128+4:((0x4030,0,0),(0x6a,0,0)),14*128+10:((0x4030,0,0),(0x72,0,0))}
    for i,(a,b) in enumerate(zip(old,cells)):
        if i in prior_pillars: assert (a,b)==prior_pillars[i]
        else: assert a[0]&0xf000==b[0]&0xf000 and a[2]==b[2]
