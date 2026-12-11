"""Mute the ceremonial aisle's yellow bands using the Rift's existing violet palette.
Native Map Factory preserves the original 50x45 map, collision, shape and all exits.
No new art sheet or map resource. Apply once to fbf22227bb's map.
"""
from pathlib import Path
import sys
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
s=m.Source.get('map_180'); p=Path('games/tbs/src/map/map_180'); t=m.Tables(s,full=True)
rows=(p/'map.txt').read_text().splitlines(); header=rows[0]; grid=[row.split() for row in rows[1:]]
assert s.offs[0]==(0,0)
assert s.cell(0,19,17)==(0x40f2,0,0)
# Preserve the actual tile patterns; use the native gray stone palette (1)
# instead of the yellow (4). The violet central inlay remains distinct.
old=tuple(t.mt[0xf2]); row=tuple((e&0xfff)|0x1000 for e in old)
if row not in t.mt:t.mt.append(row)
idx=t.mt.index(row); changed=[]
for y in range(10,33):
 for x in range(16,25):
  a=s.cell(0,x,y)
  if a[0]==0x40f2:
   assert a[1:]==(0,0)
   assert grid[y][x]==m.hexcell(a)
   grid[y][x]=m.hexcell((0x4000|idx,*a[1:]));changed.append((x,y))
# Preserve physical source rows: this native map has reversed overlay offsets.
(p/'map.txt').write_text(header+'\n'+'\n'.join(' '.join(row) for row in grid)+'\n');(p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
print('Recolored',len(changed),'floor cells; collision and shapes unchanged; metatile',idx)
