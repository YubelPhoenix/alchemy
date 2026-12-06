import sys, pathlib, json, collections
sys.path.insert(0,'tools/ashfall_devkit/map_factory');import mapfab
# This rebuild recipe is pinned to the original Pass449 geometry; do not rerun on an edited map.
import subprocess
for name in ('map.txt','metatiles.tsv'):
 path='games/tbs/src/map/map_182/'+name
 assert pathlib.Path(path).read_bytes()==subprocess.check_output(['git','show','a51e57000c:'+path]), 'Requires exact Pass449 input '+path
s=mapfab.Source.get('map_182'); t=mapfab.Source.get('map_180')
assert s.key[:5]==t.key[:5] and s.d['header'][7:10]==t.d['header'][7:10]
W,H=s.W,s.H
old={(x,y) for y in range(H) for x in range(W) if s.cell(0,x,y)[1]!=255}
# Two alternate circuits: lower gallery links the original echo approach to the vertical spine;
# upper lantern court joins the mid-level passage, old dead end, and northern corridor.
rects=[(17,22,8,6),(14,24,3,3),(19,28,3,3),(20,8,10,5),(21,5,3,3),(22,13,3,4),(20,10,2,2),(24,5,12,2),(24,7,9,2)]
added={(x,y) for a,b,w,h in rects for x in range(a,a+w) for y in range(b,b+h)}-old
floor=old|added
protected={(x,y) for y in range(H) for x in range(W) if s.cell(0,x,y)[1] not in (0,255)}
# Keep old door artwork, echo triggers and local arrival positions exactly.
for x,y in list(protected):
 if s.cell(0,x,y)[1] in (1,2,3,4,5):protected|={(x+dx,y+dy) for dx in range(-1,2) for dy in range(-2,2)}
# Preserve complete native north wall and lantern art.
protected|={(x,y) for y in range(3) for x in range(W)}
# Repaint local seams only. Existing walkable coordinates and triggers are invariant.
affected={(x+dx,y+dy) for x,y in added for dx in range(-1,2) for dy in range(-3,2) if 0<=x+dx<W and 0<=y+dy<H}-protected
cells=list(s.d['cells']); mt=[tuple(a) for a in s.d['mt']]; idx={r:i for i,r in enumerate(mt)}
assert s.d['shapes'][0]==t.d['shapes'][0]
def put(x,y,src,sx,sy,beh):
 for li,(ox,oy) in enumerate(s.offs):
  p,b,z=src.cell(li,sx,sy); row=tuple(src.d['mt'][p&4095]); i=idx.get(row)
  if i is None:i=len(mt);mt.append(row);idx[row]=i
  cells[(oy+y)*128+ox+x]=((p&0xf000)|i,beh if li==0 else 0,0)
def tile(x,y):
 if (x,y) in floor:
  # Stone floor is sampled from the Throne, matching the same Umbral palette and native sheets.
  # Inlay bands mark the two main chamber axes. Side and south trim remain native.
  west=(x-1,y) not in floor; east=(x+1,y) not in floor;south=(x,y+1) not in floor
  if west: sx,sy=14,32 if south else 14
  elif east:sx,sy=26,32 if south else 14
  elif south:sx,sy=16+(x%2),32
  else:
   sx=20 if (x in (21,23) and (8<=y<=12 or 22<=y<=27)) else 16+(x%2)
   sy=14
  put(x,y,t,sx,sy,0)
 else:
  # North walls retain the native three-cell-high masonry and purple lamps.
  down=next((k for k in (1,2,3) if (x,y+k) in floor),None)
  if down:
   # Only use paired torch cells when the complete motif fits the wall.
   col=x%6; left=x if col==1 else x-1; right=left+1
   pair=col in (1,2) and all((v,y) in affected and (v,y) not in floor and (v,y+down) in floor for v in (left,right))
   sx=(7 if col==1 else 8) if pair else (6 if x%2==0 else 9);put(x,y,s,sx,3-down,255)
  elif (x,y-1) in floor:put(x,y,s,0,0,255)
  # Side trims already sit on the walkable edge; no duplicate external columns.
  elif (x+1,y) in floor or (x-1,y) in floor:put(x,y,s,0,0,255)
  else:put(x,y,s,0,0,255)
for x,y in sorted(affected):tile(x,y)
# Keep the existing light-and-shadow wall/door art at all original entrances.
# Retain a pair of distinctive broken stone motifs in each new room, off the through-routes.
for x,y,sx,sy in [(18,23,16,12),(23,26,15,13),(28,9,16,12),(28,11,15,13)]:
 if (x,y) in added:put(x,y,t,sx,sy,255)
# Do not create a detached wall cap above the Ritual doorway.
if (26,13) in affected:put(26,13,s,26,13,255)
# Remove only the orphaned half-lamp overlays next to the newly opened mid corridor.
# The underlying door metatiles, triggers and collision remain untouched.
for x,y in [(20,15),(20,16),(25,15),(25,16)]:
 ox,oy=s.offs[1];cells[(y+oy)*128+x+ox]=s.cell(1,6,0)
for x,y in old:
 assert cells[y*128+x][1]==s.cell(0,x,y)[1],(x,y)
for x,y in protected:
 if 0<=x<W and 0<=y<H:
  for li,(ox,oy) in enumerate(s.offs):
   if li==1 and (x,y) in [(25,15),(25,16)]:continue
   assert cells[(oy+y)*128+ox+x]==s.cell(li,x,y),(x,y,li)
# Check all walkable cells form one component (including original door cells).
walk={(x,y) for y in range(H) for x in range(W) if cells[y*128+x][1]!=255};seen={(26,31)};q=list(seen)
for x,y in q:
 for p in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
  if p in walk and p not in seen:seen.add(p);q.append(p)
assert seen==walk,(len(walk),len(seen))
# Preserve original native grid windows and all out-of-window cells, write exact full table.
p=pathlib.Path('games/tbs/src/map/map_182'); oldtext=(p/'map.txt').read_text(); lines=oldtext.splitlines(); rows=[l.split() for l in lines[1:]]
for x,y in affected:
 for ox,oy in s.offs:rows[y+oy][x+ox]=mapfab.hexcell(cells[(y+oy)*128+x+ox])
for x,y in [(18,23),(23,26),(28,9),(28,11)]:
 if (x,y) in added:
  for ox,oy in s.offs:rows[y+oy][x+ox]=mapfab.hexcell(cells[(y+oy)*128+x+ox])
for x,y in [(20,15),(20,16),(25,15),(25,16)]:
 ox,oy=s.offs[1]; rows[y+oy][x+ox]=mapfab.hexcell(cells[(y+oy)*128+x+ox])
(p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
(p/'metatiles.tsv').write_text(mapfab.table_text((p/'metatiles.tsv').read_text().splitlines()[0],mt,True))
print(json.dumps({'base':'a51e57000c','size':[W,H],'rects':rects,'old_walkable':len(old),'new_walkable':len(walk),'added_walkable':len(walk-old),'all_reachable':len(seen),'preserved_trigger_cells':sorted((x,y,s.cell(0,x,y)[1]) for x,y in old if s.cell(0,x,y)[1]!=0),'native_art_sources':['map_182','map_180'],'metatiles':len(mt),'painted_cells':len(affected)},indent=2))
