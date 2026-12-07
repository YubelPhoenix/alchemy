"""Second pass on the existing Throne map. Claude's Map Factory reads/adopts the
native map cells and serializes the original layer windows and metatile tables.
Only the private throne sheet is changed. Runtime flags/exit/height stay intact
except intentionally impassable statue footprints on flat gallery floor.
"""
from pathlib import Path
from types import SimpleNamespace
import sys, json
from PIL import Image, ImageDraw
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
s=m.Source.get('map_180'); maze=m.Source.get('map_182'); babi=m.Source.get('map_123')
p=Path('games/tbs/src/map/map_180'); t=m.Tables(s,full=True)
layers=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
sheet=Image.open(p/'throne_tiles_a.png').copy()
used=set()
for q in (s,maze):
 for li in range(3):
  base=q.d['header'][7+li]*512
  for y in range(q.H):
   for x in range(q.W):
    v=q.cell(li,x,y)[0];used.update(base+(e&1023) for e in q.d['mt'][v&4095])
for v in s.d['animationInventory']['destinationTiles']+s.d['animationInventory']['sourceTiles']:used.add(v+512)
slots=iter(sorted(set(range(513,1024))-used)); cache={}; changed=set()
# Retain the native palette, reserve all original animation frames and deduplicate new art.
def tileid(tile):
 k=bytes(tile.getdata())
 if k not in cache:
  a=next(slots); idx=a-512; sheet.paste(tile,((idx%32)*8,(idx//32)*8));cache[k]=a
 return cache[k]
def stamp(x,y,patch,palette,solid=False):
 row=tuple((palette<<12)|tileid(patch.crop(((k%2)*8,(k//2)*8,(k%2+1)*8,(k//2+1)*8))) for k in range(4))
 if row not in t.mt:t.mt.append(row)
 o=layers[0][y*s.W+x];layers[0][y*s.W+x]=((o[0]&0xf000)|t.mt.index(row),255 if solid else o[1],o[2]);changed.add((x,y))
 # Existing gallery overlays have no semantic triggers; remove orphan shadows only.
# Center the seat along the actual 328px throne/stair axis. Copy private seat pixels,
# preserving the established gilded frame and native Rift palette.
chair=Image.new('P',(48,32),2)
for dy in range(2):
 for dx in range(2):
  v=s.cell(0,19+dx,3+dy)[0];mt=s.d['mt'][v&4095]
  for k,e in enumerate(mt):
   a=e&1023;idx=a-512;tile=sheet.crop(((idx%32)*8,(idx//32)*8,(idx%32)*8+8,(idx//32)*8+8))
   chair.paste(tile,(8+dx*16+(k%2)*8,dy*16+(k//2)*8))
for dy in range(2):
 for dx in range(3):stamp(19+dx,3+dy,chair.crop((dx*16,dy*16,dx*16+16,dy*16+16)),5,True)
# Native palace monuments: isolate the high-contrast stone carving from Babi's
# throne-room statue, suppress red carpet/green floor, translate to Rift stone.
im,_=m.project().render(babi.row); crop=im.convert('RGB').crop((9*16,47*16,11*16,50*16))
from colorsys import rgb_to_hsv
statue=Image.new('P',(32,48)); data=[]
for r,g,b in crop.getdata():
 h,sa,v=rgb_to_hsv(r/255,g/255,b/255)
 if (sa>.25 and (.22<h<.55 or h<.10 or h>.94)) or v<.20:data.append(0)
 else:data.append(min(7,max(3,int(v*8))))
statue.putdata(data)
# Native floor beneath the sculpture, rather than an abrupt solid-colour tile.
# The plinth has its own gold/purple border; all prop footprints are solid.
for ox,oy in ((16,6),(23,6),(13,18),(29,27)):
 for dy in range(3):
  for dx in range(2):
   x,y=ox+dx,oy+dy
   assert s.cell(0,x,y)[1]==0 and s.cell(0,x,y)[2]==0,(x,y,s.cell(0,x,y))
   patch=statue.crop((dx*16,dy*16,dx*16+16,dy*16+16)); bg=Image.new('P',(16,16),2)
   bg.putdata([v or 14 for v in patch.getdata()]);stamp(x,y,bg,3,True)
# Four patterned planar sigils in the galleries. They are inlaid stone, not new
# portals or puzzle triggers. Leave every existing behavior and shape untouched.
for ox,oy in ((16,14),(23,14),(17,22),(23,22),(16,30),(23,30)):
 plate=Image.new('P',(32,32),1);d=ImageDraw.Draw(plate)
 d.rectangle((0,0,31,31),outline=3);d.rectangle((2,2,29,29),outline=4)
 d.polygon([(16,3),(29,16),(16,29),(3,16)],outline=6,width=2)
 d.polygon([(16,9),(23,16),(16,23),(9,16)],fill=2,outline=7)
 d.line((16,3,16,29),fill=5);d.line((3,16,29,16),fill=5)
 for dy in range(2):
  for dx in range(2):
   x,y=ox+dx,oy+dy;assert s.cell(0,x,y)[1]==0 and s.cell(0,x,y)[2]==0,(x,y)
   stamp(x,y,plate.crop((dx*16,dy*16,dx*16+16,dy*16+16)),13)
# Replace one split gallery torch with full native two-cell wall fixture; both
# original collision and shape are copied exactly, so no geometry is altered.
for dx in range(3):
 for dy in range(2):
  x,y=28+dx,24+dy
  for li in range(3):
   a=t.adopt(maze,maze.cell(li,7+dx,1+dy),li);o=layers[li][y*s.W+x];layers[li][y*s.W+x]=(a[0],o[1],o[2])
  changed.add((x,y))
header=(p/'map.txt').read_text().splitlines()[0];fill=m.viewer.hexcell(header.split('fill:')[1],True)
(p/'map.txt').write_text(header+'\n'+m.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill).split('\n',1)[1]);(p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True));sheet.save(p/'throne_tiles_a.png')
print(json.dumps({'cells_modified':len(changed),'unique_new_tiles':len(cache),'metatiles':len(t.mt),'actor_positions':{'???':[328,104],'??? Heart':[376,152]},'source':'Babi palace native monuments and throne; map-local inlay; native Maze wall fixtures'},indent=2))
