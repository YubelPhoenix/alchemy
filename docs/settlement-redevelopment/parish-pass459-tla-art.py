"""Map-local cross-game art port, based on the exact Parish court checkpoint.

Read native TLA map/tileset sources, preserve their indexed silhouettes, remap
colors into Parish's existing palette, and allocate only character slots unused
by *any* existing metatile row. The three map layer offsets and all packed
collision/shape fields stay unchanged. No TLA engine, shared sheet or palette
changes. Donor map 009 / set06 (Daila); map160 / set73 (Izumo geometry, normal
set73 palette). The local recovery doesn't contain the new upstream commit.
Run from repo root. Preview by default, --apply to write source.
"""
from pathlib import Path
import argparse, re, sys, json, subprocess, hashlib
from PIL import Image
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
V=mapfab.viewer
ROOT=Path('games/tla/src'); DEST=Path('games/tbs/src/map/map_editor_parishexterior')
PARENT='1b507ff0eb'

def donor(n,ts):
 p=ROOT/'map'/f'map_{n:03}'; a=ROOT/'graphics'/'tileset'/f'set_{ts:02}'
 s=(p/'map.s').read_text();hd=V.args(re.search(r'map_header (.*)',s)[1]);layers=[V.args(x) for x in re.findall(r'map_layer (.*)',s)]
 mt=V.table((p/'metatiles.tsv').read_text(),['u16']*4);ls=(p/'grid_metatile.tsv').read_text().splitlines();f=re.search(r'fill:([a-f0-9]+)\s+at:(\d+),(\d+)',ls[0]);grid=[int(f[1],16)]*16384;ox,oy=int(f[2]),int(f[3])
 for y,line in enumerate(ls[1:],oy):
  for x,w in enumerate(line.split(),ox):grid[y*128+x]=int(w,16)
 seq=0
 for i,w in enumerate(grid):
  if w&4095==4095:grid[i]=w&0xf000|seq;seq+=1
 pal=list(Image.open(a/'palette.png').convert('RGB').get_flattened_data());art=[]
 for c in 'abc':
  im=Image.open(a/f'tiles_{c}.png');art.append((im.width,[v&15 for v in im.get_flattened_data()]))
 return dict(header=hd,layers=layers,mt=mt,cells=[(v,0,0) for v in grid],palette=pal,art=art,paths=[str(p/'map.s'),str(p/'metatiles.tsv'),str(p/'grid_metatile.tsv'),str(a/'palette.png'),*[str(a/f'tiles_{c}.png') for c in 'abc']])

def indexed_cell(d,li,x,y):
 ox,oy=d['layers'][li][:2];m=d['cells'][((oy//2+y)%128)*128+(ox//2+x)%128][0]&4095
 out=[None]*256
 for j,e in enumerate(d['mt'][m]):
  t=V.tile_pixels(d['art'],d['header'][7+li]*512+(e&1023),e)
  for k,v in enumerate(t):out[(j//2*8+k//8)*16+j%2*8+k%8]=(e>>12,v)
 return out

def rgb_cell(d,li,x,y):
 return [d['palette'][p*16+v] if v else None for p,v in indexed_cell(d,li,x,y)]

def overlay(bottom,top):return [b if t is None else t for b,t in zip(bottom,top)]

def run(apply,preview):
 for name in ['map.txt','metatiles.tsv','tiles_a.png','palette.png']:
  assert (DEST/name).read_bytes()==subprocess.check_output(['git','show',PARENT+':'+str(DEST/name)]),name
 s=mapfab.Source.get('map_editor_parishexterior');d=s.d;daila=donor(9,6);izumo=donor(160,73)
 oldmt=[tuple(r) for r in d['mt']];mt=list(oldmt);used={(e&1023)-512 for r in mt for e in r if (e&1023)>=512};free=iter(sorted(set(range(512))-used))
 im=Image.open(DEST/'tiles_a.png');indices=[v&15 for v in im.get_flattened_data()];w=im.width; assert w==256
 pal=[d['palette'][i*16:i*16+16] for i in range(14)]
 tiles={};rows={r:i for i,r in enumerate(mt)};cells=list(d['cells']);records=[];imports=[]
 # Ground from the existing unobstructed grass cell. Every source pixel with
 # palette index 0 is transparent; no black boxes or copied foreign grass.
 grass=rgb_cell(d,0,11,3); assert all(c is not None for c in grass)
 def art(li,x,y,n):
  ox,oy=s.offs[li];i=(y+oy)*128+x+ox;old=cells[i];new=((old[0]&0xf000)|n,*old[1:]);cells[i]=new
  if old!=new:records.append([li,x,y,old[0],new[0]])
 def encode(pixels):
  row=[]
  for j in range(4):
   pix=tuple(pixels[(j//2*8+k//8)*16+j%2*8+k%8] for k in range(64))
   assert all(v is not None for v in pix)
   # Keep original palette intact. Per-tile quantization permits native 4bpp.
   def dist(a,b):return 2*(a[0]-b[0])**2+3*(a[1]-b[1])**2+(a[2]-b[2])**2
   scores=[]
   for p,colors in enumerate(pal):
    inds=tuple(min(range(1,16),key=lambda i:dist(c,colors[i])) for c in pix)
    scores.append((sum(dist(c,colors[i]) for c,i in zip(pix,inds)),p,inds))
   _,p,inds=min(scores)
   if inds not in tiles:
    t=next(free);tiles[inds]=t
    for k,i in enumerate(inds):indices[(t//32*8+k//8)*w+t%32*8+k%8]=i
   row.append(p*4096+512+tiles[inds])
  row=tuple(row)
  if row not in rows:rows[row]=len(mt);mt.append(row)
  return rows[row]
 def place(name,source,rect,at,make):
  x0,y0,ww,hh=rect;tx,ty=at
  for dy in range(hh):
   for dx in range(ww):
    x,y=tx+dx,ty+dy;assert s.cell(0,x,y)[1]==255,(name,x,y,'not blocked')
    pix=make(x0+dx,y0+dy)
    art(0,x,y,encode(pix));art(1,x,y,20);art(2,x,y,160)
  imports.append(dict(name=name,donor=source,rect=rect,target=at,shape='existing blocked footprint; no collision change'))
 def well(x,y):
  return overlay(overlay(grass,rgb_cell(daila,1,x,y)),rgb_cell(daila,2,x,y))
 # Replace the previously redundant barrel/log pair on the elevated west terrace.
 place('Daila stone well','map_009/set_06',(14,19,2,2),(4,9),well)
 # Izumo round deciduous tree, native canopy pixels; deliberately subdued ochre
 # / olive variants. Source trunk is baked into the bottom ground row: retain
 # its three trunk indices, not the surrounding foreign grass/shadow.
 fall=[None,(216,192,104),(200,176,88),(184,152,72),(168,128,64),(152,104,56),(128,80,48),(80,56,48),(192,176,80),(176,160,64),(160,144,56),(136,120,56),(112,96,48),(128,104,64),(80,72,48),(120,136,56)]
 olive=[None,(176,200,112),(144,184,96),(128,168,88),(104,160,80),(88,136,64),(72,104,48),(56,72,40),(176,184,96),(144,168,80),(128,152,64),(104,128,56),(80,104,48),(96,112,64),(64,80,48),(96,144,64)]
 def tree(colors):
  def make(x,y):
   if y==33:
    trunk=[{10:(144,112,80),11:(112,72,56),12:(96,56,48)}.get(v) if p==10 else None for p,v in indexed_cell(izumo,0,x,y)]
   else:trunk=[None]*256
   top=[colors[v] if v and p==12 else None for p,v in indexed_cell(izumo,1,x,y)]
   return overlay(overlay(grass,trunk),top)
  return make
 for at,colors,name in [((0,28),fall,'ochre tree'),((6,28),olive,'olive tree'),((30,28),fall,'ochre tree')]:
  place('Izumo '+name,'map_160/set_73',(25,30,3,4),at,tree(colors))
 # Native Izumo two-row retaining cliff. Keep every stair cell, height and
 # trigger, replacing the repeated timber-looking face with natural rock.
 rock={1:(184,184,160),2:(168,176,152),3:(144,152,136),4:(128,136,120),5:(104,120,104),6:(88,104,88),7:(72,88,72),8:(56,72,56),9:(104,168,88),10:(96,160,80),11:(96,160,80),12:(80,152,64),13:(72,136,64),14:(88,136,120),15:(40,48,40)}
 def cliff(x,y):
  raw=indexed_cell(izumo,0,x,y);assert all(p==2 and v in rock for p,v in raw)
  return [rock[v] for p,v in raw]
 for x in [*range(8),*range(10,16),*range(20,36)]:
  place('Izumo retaining rock','map_160/set_73',(9,19,1,2),(x,13),cliff)
 assert len(mt)<4096 and len(tiles)<=512-len(used)
 assert all(a[1:]==b[1:] for a,b in zip(cells,d['cells']))
 d2=dict(d,cells=cells,mt=mt,art=[(w,indices),*d['art'][1:]])
 result=V.Project.render_detailed(None,0,scene_data=d2)[0];result.save(preview)
 if apply:
  im.putdata(indices);im.save(DEST/'tiles_a.png')
  old=(DEST/'metatiles.tsv').read_text();(DEST/'metatiles.tsv').write_text(old.rstrip('\n')+'\n'+''.join('\t'.join(f'0x{v:04x}' for v in r)+'\n' for r in mt[len(oldmt):]))
  lines=(DEST/'map.txt').read_text().splitlines();grid=[r.split() for r in lines[1:]]
  for li,x,y,old,new in records:
   ox,oy=s.offs[li];i=(y+oy)*128+x+ox;assert grid[y+oy][x+ox]==mapfab.hexcell(d['cells'][i]);grid[y+oy][x+ox]=mapfab.hexcell(cells[i])
  (DEST/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n')
  assert V.grid((DEST/'map.txt').read_text())[1]==cells
 print(json.dumps(dict(parent=PARENT,imports=imports,new_tiles=sorted(tiles.values()),new_metatiles=len(mt)-len(oldmt),changed_art_words=len(records),changes=records,collision_records_preserved=len(cells),donor_hashes={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in daila['paths']+izumo['paths']}),indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--apply',action='store_true');p.add_argument('--preview',required=True);a=p.parse_args();run(a.apply,a.preview)
