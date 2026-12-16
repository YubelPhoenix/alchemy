"""Round80: rebuild coherent lane circuit using local native art, no terrain changes.
Run on e383ae4694. Preserve every collision/shape word and every structure.
"""
from pathlib import Path
import sys, json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
name='map_editor_mournhollow'
s=m.Source.get(name);p=Path('games/tbs/src/map')/name/'map.txt'
lines=p.read_text().splitlines();grid=[r.split() for r in lines[1:]]
changes=[]
def edit(li,x,y,art):
 a=s.cell(li,x,y); ox,oy=s.offs[li]
 if a[0]==art:return
 grid[y+oy][x+ox]=m.hexcell((art,*a[1:]));changes.append((li,x,y,a[0],art))
def ground(x,y,art):
 assert s.cell(0,x,y)[1:]==(0,0), (x,y,s.cell(0,x,y))
 assert s.cell(2,x,y)[0]==26
 # Only reclaim native grass or worn earth; keep trees/props/other art.
 assert s.cell(0,x,y)[0] in (0x8003,0x80e6,0x80e7,0x80e8), (x,y)
 assert s.cell(1,x,y)[0] in (26,*range(0x3a2,0x3aa)),(x,y,s.cell(1,x,y))
 edit(0,x,y,art)
 if art!=0x8003:edit(1,x,y,26)
# A two-cell northern connection, routed below the tree instead of through it.
for x,y in [(27,8),(28,8),(29,8),(30,8),(27,9),(30,9)]:ground(x,y,0x80e7)
# Door approaches turn around the eastern lane's existing standing trees.
# Retain a continuous two-tile path with irregular, grass-reclaimed shoulders.
for y in range(10,18):
 ground(30,y,0x80e6 if y>=12 else 0x80e7)
 ground(31,y,0x80e7)
 ground(32,y,0x80e8 if y>=12 else 0x80e7)
# Southern lane: link cottage door, loading yard, and eastern loop.
for x in range(26,32):ground(x,18,0x80e7)
for x in (27,29,30,31,32):
 if s.cell(0,x,19)[1:]==(0,0) and s.cell(0,x,19)[0] in (0x8003,0x80e7) and s.cell(1,x,19)[0] in (26,*range(0x3a2,0x3aa)) and s.cell(2,x,19)[0]==26:ground(x,19,0x80e7)
# Remove the false dead-end road beside the house, leave a worn approach to its crate.
for x,y in [(34,12),(34,15),(34,16)]:ground(x,y,0x8003)
# A complete fir from the same native map in an existing non-walkable strip;
# no new collision or blocked access. This breaks up the bare northern edge.
for dy in range(3):
 for li in range(3):
  src=s.cell(li,2,11+dy);dst=s.cell(li,18,1+dy)
  assert src[1:]==dst[1:],(li,dy,src,dst)
  edit(li,18,1+dy,src[0])
p.write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n')
new=m.viewer.grid(p.read_text())[1]
assert all(a[1:]==b[1:] for a,b in zip(s.d['cells'],new))
assert sum(a!=b for a,b in zip(s.d['cells'],new))==len(changes)
print(json.dumps({'changed':changes,'all_physical_words_preserved':len(new)},indent=2))
