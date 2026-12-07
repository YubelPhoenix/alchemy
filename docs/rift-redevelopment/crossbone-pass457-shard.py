"""Append-only native composite fragment. No map allocation, donor events, or story changes."""
from pathlib import Path
from types import SimpleNamespace
import sys,json,subprocess
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab,composite
p=Path('games/tbs/src/map/map_191');s=mapfab.Source.get('map_191');d=mapfab.Source.get('map_010')
for name in ('map.txt','metatiles.tsv','palette.png','tiles_a.png','tiles_d.png'):
 assert (p/name).read_bytes()==subprocess.check_output(['git','show','2108e804a7:'+str(p/name)])
# Distinct indigo/gold donor colors remain legible; soften the brightness without
# repainting the existing Rift/Kalay/dock palette or changing global graphics.
d.d['palette']=[tuple(round(min(248,max(0,0.78*v+0.12*(sum(rgb)/3)+(4 if j==2 else 0)))/8)*8 for j,v in enumerate(rgb)) if i%16 else tuple(rgb) for i,rgb in enumerate(d.d['palette'])]
c=composite.Composite(p); old_tiles=len(c.tiles);old_rows=len(c.rows)
layers=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]; original=[l[:] for l in layers]
patch={}
def donor(x,y,sx,sy,b):
 assert original[0][y*s.W+x][1]==255,(x,y)
 rows=[tuple(d.d['mt'][d.cell(li,sx,sy)[0]&4095]) for li in range(3)]
 # The native upper pillar's bottom two words are duplicated on its foreground
 # layer, where their character base resolves them. Use that actual art rather
 # than carrying an unresolved base-0 reference into the composite.
 invalid=[i for i,e in enumerate(rows[0]) if not 1<=((d.d['header'][7]*512+(e&1023))//512)<=len(d.d['art'])]
 if invalid:
  assert all(rows[0][i]==rows[2][i] for i in invalid)
  assert all(any(mapfab.viewer.tile_pixels(d.d['art'],d.d['header'][9]*512+(rows[2][i]&1023),0)) for i in invalid)
  valid=next(e for i,e in enumerate(rows[0]) if i not in invalid)
  base=list(c.translate(d,0,tuple(valid if i in invalid else e for i,e in enumerate(rows[0]))))
  upper=list(c.translate(d,2,rows[2]))
  for i in invalid:base[i]=upper[i];upper[i]=0
  cooked=[tuple(base),c.translate(d,1,rows[1]),tuple(upper)]
 else:cooked=[c.translate(d,li,rows[li]) for li in range(3)]
 for li in range(3):patch[(li,x,y)]=(cooked[li],b if li==0 else original[li][y*s.W+x][1])
# A six-cell architectural shard behind the existing wall on the north of the
# central gallery, retaining the actual columns and sun mosaic. No star/door.
for y in range(1,5):
 for x in range(17,23): donor(x,y,12+x-17,3+y-1,255)
# The centre of the fragment is newly accessible; leave both surrounding chamber
# boundaries intact. All donor examine/step behaviors are deliberately stripped.
for y in range(5,9):
 for x in range(18,22):
  if y in (6,7): donor(x,y,16+x-18,10+y-6,0)
  else: donor(x,y,12+(x%2),13,0)
# A broken south threshold, connected to the original central passage.
# Reuse native Crossbone paving on the three-cell wide mouth.
for x in (18,19,20):
 for li in range(3):
  a=s.cell(li,x,10); layers[li][9*s.W+x]=(a[0],0 if li==0 else original[li][9*s.W+x][1],original[li][9*s.W+x][2])
c.finalize();report=c.report();print('budget',json.dumps(report));assert not c.anim_use,'Unexpected donor animation: do not omit required animation script';assert not report['unresolved_tile_words'] and not report['rows_beyond_map_palette']
mt=[tuple(r) for r in s.d['mt']]; index={r:i for i,r in enumerate(mt)}
for (li,x,y),(row,b) in patch.items():
 row=tuple(c.final_word(w) for w in row); i=index.get(row)
 if i is None:i=len(mt);index[row]=i;mt.append(row)
 a=original[li][y*s.W+x];layers[li][y*s.W+x]=((a[0]&0xf000)|i,b,a[2])
# Preserve all original event cells, high bits, and shapes; all changes outside
# the new shard are prohibited. The original north/east/west walls remain.
for li in range(3):
 for y in range(s.H):
  for x in range(s.W):
   a=original[li][y*s.W+x];b=layers[li][y*s.W+x]
   if (li,x,y) not in patch and not (y==9 and x in (18,19,20)):assert a==b
   if a[1] not in (0,255):assert a==b
   assert a[2]==b[2] and a[0]&0xf000==b[0]&0xf000
header=(p/'map.txt').read_text().splitlines()[0];fill=mapfab.viewer.hexcell(header.split('fill:')[1],True)
(p/'map.txt').write_text(mapfab.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill))
(p/'metatiles.tsv').write_text(mapfab.table_text((p/'metatiles.tsv').read_text().splitlines()[0],mt,True))
unused_d=(p/'tiles_d.png').read_bytes()
c.write(p)
(p/'tiles_d.png').write_bytes(unused_d)
assert not (p/'tileset_anims.tsv').exists()
print(json.dumps({'old_tiles':old_tiles,'old_rows':old_rows,'new_tiles':len(c.tiles),'new_rows':len(c.rows),'added_walkable':19,'appended_metatiles':len(mt)-len(s.d['mt']),'budget':report},indent=2))
