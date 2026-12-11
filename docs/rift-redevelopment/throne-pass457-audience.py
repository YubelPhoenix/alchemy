"""Throne reconstruction from d26ef97374. Native Set08 architecture and Babi seat.
Only this map gets a private copy of sheet A; existing animation sources and destinations
are reserved. Room/scene IDs, actor placements, existing return exit and victory stay intact.
"""
from pathlib import Path
from types import SimpleNamespace
import sys, json, re
from PIL import Image
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
s=m.Source.get('map_180'); maze=m.Source.get('map_182'); babi=m.Source.get('map_123')
p=Path('games/tbs/src/map/map_180'); t=m.Tables(s,full=True)
assert s.cell(0,20,40)[1]==1 and s.cell(0,20,38)[1]==0
layers=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
old=[q[:] for q in layers]; changed=set()
def setcell(li,x,y,v):
 layers[li][y*s.W+x]=v;changed.add((x,y))
def copy(src,x,y,sx,sy,block=None,shape=None):
 for li in range(3):
  a=t.adopt(src,src.cell(li,sx,sy),li); o=old[li][y*s.W+x]
  # Donor pictures only; preserve local runtime flags unless intentionally solid/flat.
  b=o[1] if block is None or li else (255 if block else 0)
  z=o[2] if shape is None or li else shape
  setcell(li,x,y,(a[0],b,z))
def floor(x,y,col='purple'):
 sx,sy=(23,5) if col=='purple' else (24,6)
 copy(maze,x,y,sx,sy)
def blankoverlay(x,y):
 setcell(1,x,y,(s.cell(1,14,0)[0],0,0))
# Remove the inherited Hydros statue's two giant oval shadows and orphaned seam.
for y in range(1,45):
 for x in range(50):
  v=s.cell(1,x,y)
  if 0x7d<=v[0]&4095<=0xbd:blankoverlay(x,y)
# Audience room: continuous stone dais with purple and gold inlay, plus native columns.
# Retain the original shapes at the dais and actors at (320/336,104).
for y in range(5,11):
 for x in range(16,25):
  if s.cell(0,x,y)[2]==0:
   floor(x,y,'gold' if x in (16,24) or y==10 else 'purple')
# Three gallery carpet islands linked by a central procession route, leave side lanes clear.
for y in range(11,33):
 for x in (19,20,21):floor(x,y,'gold' if x!=20 else 'purple')
# Native carved stone column (one metatile across, four tall). Place in side aisles,
# floor beneath stays flat; all four visual cells are solid to prevent walking through.
for x,y in [(15,10),(25,10),(15,18),(25,18),(15,26),(25,26)]:
 for dy in range(4):copy(s,x,y+dy,17,1+dy,block=True,shape=0)
# Light fixtures and architectural band in side galleries, using native Maze wall art.
for x,y in [(10,14),(28,24)]:
 for dy in range(2):
  for dx in range(2):copy(maze,x+dx,y+dy,7+dx,1+dy,block=True,shape=0)
# Distinct south return landing. Keep original actual exit cells and make their visible
# threshold open instead of covered by the inherited wall strip. Spawn stays at 328,616.
for y in (38,39,40):
 for x in (19,20,21):
  floor(x,y,'gold' if x!=20 or y==38 else 'purple')
  setcell(2,x,y,(s.cell(2,20,38)[0],0,0))
# Mark the exit border in gold and retain the original TRIGGER_EXIT cells.
for x in (19,20,21):assert layers[0][40*s.W+x][1]==1
# Private native sheet A: use unused slots only; reserve all existing picture references
# and animation inputs/outputs. Preserve original pixel data in all other slots.
used=set()
for q in (s,maze):
 for li in range(3):
  base=q.d['header'][7+li]*512
  for y in range(q.H):
   for x in range(q.W):
    v=q.cell(li,x,y)[0];used.update(base+(e&1023) for e in q.d['mt'][v&4095])
for v in s.d['animationInventory']['destinationTiles']+s.d['animationInventory']['sourceTiles']:used.add(v+512)
slots=iter(sorted(set(range(513,1024))-used)); sheet=Image.open('games/tbs/src/graphics/tileset/set_08/tiles_a.png').copy()
# Render native Babi seat, isolate only its gold frame and green cushion; translate
# to the existing Rift palette 5 (antique gold + violet). No foreign palette is added.
im,_=m.project().render(babi.row); crop=im.convert('RGB').crop((12*16,41*16,14*16,43*16));
from colorsys import rgb_to_hsv
chair=Image.new('P',(32,32)); pixels=[]
for r,g,b in crop.getdata():
 h,sa,v=rgb_to_hsv(r/255,g/255,b/255)
 if sa>.45 and .07<h<.20: pixels.append(7+min(5,int(v*6)))
 elif sa>.50 and .22<h<.48: pixels.append(1+min(5,int(v*6)))
 else:pixels.append(0)
chair.putdata(pixels)
# Use native wall/floor behind the chair; transparent pixels reconstructed from actual
# local base-layer tile art, quantized to the same palette row. Chair is set into rear wall.
pal=s.d['palette'][5*16:6*16]
def nearest(c):return min(range(1,14),key=lambda j:sum((c[k]-pal[j][k])**2 for k in range(3)))
def custom(x,y,patch,block=True,palette=5):
 row=[]
 for k in range(4):
  tile=patch.crop(((k%2)*8,(k//2)*8,(k%2)*8+8,(k//2)*8+8)); a=next(slots); idx=a-512
  sheet.paste(tile,((idx%32)*8,(idx//32)*8)); row.append((palette<<12)|a)
 idx=len(t.mt); t.mt.append(tuple(row)); o=old[0][y*s.W+x];setcell(0,x,y,((o[0]&0xf000)|idx,255 if block else o[1],o[2]))
# Keep seat behind the actors, centered just left of Heart. Backdrop is drawn in native dark violet.
for dy in range(2):
 for dx in range(2):
  x,y=19+dx,3+dy
  tile=Image.new('P',(16,16)); bg=2 if dy==0 else 3
  tile.putdata([v or bg for v in chair.crop((dx*16,dy*16,dx*16+16,dy*16+16)).getdata()]);custom(x,y,tile)
# The return gate is a luminous, complete floor seal rather than an unmarked wall.
# Center of the landing is walkable; the southern half is existing exit 1.
from PIL import ImageDraw
seal=Image.new('P',(48,32),1); dr=ImageDraw.Draw(seal)
dr.ellipse((1,1,46,30), fill=2, outline=3, width=2)
dr.ellipse((5,4,42,27), outline=6,width=2)
dr.ellipse((9,7,38,24), outline=4,width=1)
# Downward chevron visibly points back toward the beacon.
dr.polygon([(17,11),(24,17),(31,11),(31,15),(24,22),(17,15)],fill=7)
for xx,yy in [(24,3),(7,16),(40,16),(24,28)]:dr.rectangle((xx-1,yy-1,xx+1,yy+1),fill=7)
for dy in range(2):
 for dx in range(3):custom(19+dx,39+dy,seal.crop((dx*16,dy*16,dx*16+16,dy*16+16)),block=False,palette=13)
# Add map-local sheet without modifying the shared native Set08 assets.
sheet.save(p/'throne_tiles_a.png'); asm=p/'map.s'; asm.write_text(asm.read_text()+'\n\t.global Tileset_UmbralThroneTilesA\nTileset_UmbralThroneTilesA:\n\t.incbin "games/tbs/src/map/map_180/throne_tiles_a.4bpp.mtf"\n\t.balign 4, 0\n')
d=Path('games/tbs/src/system/resource/directory.s'); tx=d.read_text(); entries=m.viewer.directory(tx); ix=len(entries)-entries.index('Field_Map001'); d.write_text(tx.replace('@ Build timestamp','\tresource UmbralThroneTilesA, Tileset_UmbralThroneTilesA\n@ Build timestamp',1))
f=Path('games/tbs/src/field/maps.c'); tx=f.read_text(); matches=list(re.finditer(r'\{\{([^{}]+)\}\}',tx)); match=matches[s.row]; vals=[int(v) for v in match[1].split(',')]; vals[2]=ix; f.write_text(tx[:match.start()]+'{{'+', '.join(map(str,vals))+'}}'+tx[match.end():])
header=(p/'map.txt').read_text().splitlines()[0]; fill=m.viewer.hexcell(header.split('fill:')[1],True)
(p/'map.txt').write_text(header+'\n'+m.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill).split('\n',1)[1]); (p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
print(json.dumps({'cells_modified':len(changed),'map_row':s.row,'new_resource':ix,'metatiles':len(t.mt),'exit':[(x,40) for x in (19,20,21)],'native_donor':'TBS Babi palace seat; native maze pillars/fixtures and paving','animations_reserved':True},indent=2))
