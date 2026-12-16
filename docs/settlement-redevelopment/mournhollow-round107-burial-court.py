"""Reorganize the neglected burial court using complete local native modules.
Input: Round106 e7eed6012c. Keep memorial and all five house thresholds fixed.
"""
from pathlib import Path
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
s=m.Source.get('map_editor_mournhollow'); p=Path('games/tbs/src/map')/s.dir/'map.txt'
lines=p.read_text().splitlines();g=[r.split() for r in lines[1:]]
changes={}
def put(li,x,y,a):
 ox,oy=s.offs[li];g[y+oy][x+ox]=m.hexcell(a);changes[(li,x,y)]=a
def cell(x,y,ground=0x8003,obj=26,solid=False):
 assert s.cell(0,x,y)[1] in (0,255) and s.cell(0,x,y)[2]==0 and s.cell(2,x,y)[0]==26,(x,y)
 put(0,x,y,(ground,255 if solid else 0,0));put(1,x,y,(obj,0,0))
# Remove disconnected stones, old railing fragments and rubble in the court only.
for x,y in [(4,14),(4,15),(5,14),(3,15),(9,14),(5,16),(8,16),(3,17),(4,17),(6,18),(9,17),(10,18)]:cell(x,y)
# Complete low northern railing: two intact posts with their lower segments,
# one horizontal rail. Retain the existing dead tree as the central landmark.
for x in (3,5):
 cell(x,13,obj=0x32b,solid=True);cell(x,14,obj=0x327,solid=True)
cell(4,13,obj=0x325,solid=True)
# Five existing grave markers, in two ordered rows plus the isolated eastern grave.
for x,y,t in [(3,15,0x3a0),(5,15,0x3a1),(3,17,0x3a1),(5,17,0x3a0),(9,16,0x3a0)]:cell(x,y,obj=t,solid=True)
# Worn central aisle links the south street to the graves and loops east to the memorial.
for x,y in [(4,15),(4,16),(4,17),(4,18),(4,19),(5,18),(6,18),(7,18),(8,18),(9,18),(10,18),(10,17),(10,16),(10,15),(10,14),(10,13),(9,13),(8,13),(8,14),(8,15),(9,15),(11,14)]:
 if (x,y)==(11,14):continue # retain the paved original memorial approach
 cell(x,y,ground=0x80e7)
# Retain a pair of damaged native stones at the south-west margin, off the aisle.
cell(2,19,obj=0x3ac,solid=True);cell(2,20,obj=0x3ae,solid=True)
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in g)+'\n')
new=m.viewer.grid(p.read_text())[1]
assert all(a[2]==b[2] for a,b in zip(s.d['cells'],new))
print(json.dumps({'changed_words':sum(a!=b for a,b in zip(s.d['cells'],new)),'physical_changes':sum(a[1:]!=b[1:] for a,b in zip(s.d['cells'],new))},indent=2))
