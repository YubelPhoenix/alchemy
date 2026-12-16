"""Distinct native world fragments in the Archive's two galleries.
Use Composite's append-only donor translation on the exact Round98 archive.
The original metatile indices, shape table, event bits, geometry and furniture
remain unchanged. Only layer-zero floor art and the local shelf palette change.
"""
from pathlib import Path
import sys
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
from composite import Composite
s=m.Source.get('fab_rift_archive'); p=Path('games/tbs/src/map')/s.dir
assert (s.W,s.H,s.offs)==(38,38,[(0,0),(38,0),(0,38)])
assert len(s.d['mt'])==48
v=m.Source.get('map_005'); palace=m.Source.get('map_123')
# Native two-by-two repeat of Vale wood, and native palace diamond pavers.
# Only native layer-zero floor tiles are taken; no donor behaviors or objects.
wood=[[v.cell(0,6+dx,7+dy) for dx in range(2)] for dy in range(2)]
assert [[c[0]&4095 for c in r] for r in wood]==[[0xa9,0xaa],[0x80,0x7f]]
stone=palace.cell(0,43,7);assert stone==(145,0,0)
# Existing shelf bank belongs exclusively to the bookcases; mute saturation
# without modifying donor art or the palette of any other location.
comp=Composite(p)
assert len(comp.rows)==7
assert {i for i,t in enumerate(s.d['mt']) if any(e and e>>12==0 for e in t)}==set(range(27,36))
row=comp.rows[0]
def muted(rgb):
 r,g,b=rgb; lum=(3*r+6*g+b)//10
 return tuple(max(0,min(248,round(((c+lum)*0.5*k)/8)*8)) for c,k in zip(rgb,(0.68,0.65,0.75)))
comp.rows[0]=[row[0]]+[muted(c) for c in row[1:]]
wood_rows=[comp.translate(v,0,tuple(v.d['mt'][c[0]&4095]),(65,65,68)) for r in wood for c in r]
stone_row=comp.translate(palace,0,tuple(palace.d['mt'][stone[0]&4095]),(69,73,78))
comp.finalize()
mt=list(map(tuple,s.d['mt']))
def add(row):
 r=tuple(comp.final_word(w) for w in row)
 if r not in mt:mt.append(r)
 return mt.index(r)
wood_ids=list(map(add,wood_rows)); stone_id=add(stone_row)
# Keep a one-cell margin of original Rift masonry, separating the transplanted
# chambers from the connecting spine. Original blocked furniture stays blocked.
text=(p/'map.txt').read_text().splitlines(); grid=[r.split() for r in text[1:]]; changed=[]
for room,x0,y0,x1,y1 in [('vale',4,13,14,23),('palace',24,8,34,19)]:
 for y in range(y0,y1+1):
  for x in range(x0,x1+1):
   c=s.cell(0,x,y)
   if c[0]!=9:continue
   assert c[1] in (0,255) and c[2]==0
   mid=wood_ids[((y-y0)%2)*2+(x-x0)%2] if room=='vale' else stone_id
   grid[y][x]=m.hexcell((mid,c[1],c[2]));changed.append((room,x,y))
unused={name:(p/name).read_bytes() for name in ("tiles_b.png","tiles_c.png","tiles_d.png")}
assert len(comp.tiles)<=512
comp.write(p)
for name,raw in unused.items():(p/name).write_bytes(raw)
(p/'map.txt').write_text(text[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n')
(p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],mt,True))
print('changed',len(changed),'new metatiles',len(mt)-48,comp.report())
