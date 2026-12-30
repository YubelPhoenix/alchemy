import pathlib,sys,json,collections,re
R=pathlib.Path.cwd();O=R.parent/'round488';sys.path.insert(0,str(R/'tools/ashfall_devkit/map_factory'))
import mapfab as mf, assetforge as af, townforge as tf, sim,core
from PIL import Image
S=mf.Source.get('fab_eldermere');D=mf.Source.get('map_031');W,H=S.W,S.H
P=R/'games/tbs/src/map/fab_eldermere'; original=mf.parse_grid((P/'map.txt').read_text(),W,H)
t=mf.Tables(S,existing=(S.d['mt'],S.d['shapes'])); b=mf.Builder.__new__(mf.Builder);b.primary=S;b.tables=t;b.composite=False;b.comp=None
b.spec=dict(label='EldermereR488Local');b.m=mf.Model(W,H,t,[a[0] for a in original]);b.m.layers=[a.copy() for a in original];b.elev=0;b.seed=488
lib=O/'native.tsv';lib.write_text((R/'tools/ashfall_devkit/map_factory/prefabs/eldermere.tsv').read_text()+'\nprefab\tstairs\tmap_031\t13\t1\t2\t4\tstairs,terrace\t\t0\n')
b.lib=mf.Library(str(lib),mixed=True)
plan=tf.Plan(json.loads((R/'docs/maritime-redevelopment/round218/eldermere-town.json').read_text()));plan.layout()
review=af.donor_review(dict(source='map_031',origin=[13,1],w=2,h=4,cells=[],overhead=[]));(O/'donor-review.json').write_text(json.dumps(review,indent=2))
used={S.d['header'][7+li]*512+(w&1023) for li in range(3) for r in S.d['mt'] for w in r}
used.update(i+512 for i in S.d['animationInventory']['destinationTiles'] if i<1536)
used.update(i+512 for i in S.d['animationInventory']['sourceTiles'] if i<1536)
imports=[]; imported={}; changed_banks=set()
def native_picture(li,x,y):
 c=D.cell(li,x,y)
 if li and D.transparent(li,c[0]&4095):return clear1
 out=[]
 for word in D.d['mt'][c[0]&4095]:
  a=D.d['header'][7+li]*512+(word&1023);q=S.d['header'][7+li]*512+(word&1023)
  v=mf.viewer.tile_pixels(D.d['art'],a,word)
  if v==mf.viewer.tile_pixels(S.d['art'],q,word) and all(D.d['palette'][(word>>12)*16+i]==S.d['palette'][(word>>12)*16+i] for i in v if i):out.append(word);continue
  pixels=tuple(None if i==0 else tuple(D.d['palette'][(word>>12)*16+i]) for i in v)
  key=(li,pixels)
  if key in imported:out.append(imported[key]);continue
  colors=set(pixels)-{None}; choices=[]
  for pal in range(14):
   lut={tuple(color):i for i,color in enumerate(S.d['palette'][pal*16:(pal+1)*16]) if i}
   if colors<=lut.keys():choices.append((pal,tuple(0 if p is None else lut[p] for p in pixels)))
  if not choices:
   # Existing atmosphere palette is protected. Choose closest native palette row; record error.
   candidates=[]
   for pal_ in range(14):
    row=S.d['palette'][pal_*16:(pal_+1)*16]; lut={c:min(range(1,16),key=lambda j:sum((c[k]-row[j][k])**2 for k in range(3))) for c in colors}; err=sum(sum((c[k]-row[lut[c]][k])**2 for k in range(3)) for c in pixels if c is not None)
    candidates.append((err,pal_,tuple(0 if c is None else lut[c] for c in pixels)))
   err,pal,p=min(candidates); assert err<=64*32*32,(li,x,y,word,err); imports.append(dict(source=[li,x,y,word],palette=pal,palette_squared_error=err))
  else:pal,p=next((k for k in choices if k[0]==word>>12),choices[0])
  lo=max(512,S.d['header'][7+li]*512);hi=min(2048,S.d['header'][7+li]*512+1024)
  # use exact existing tile if present; else new slot, never replacing an existing reference.
  n=next((n for n in range(lo,hi) if tuple(mf.viewer.tile_pixels(S.d['art'],n,0))==p),None)
  if n is None:
   n=next(n for n in range(lo,hi) if n not in used);block,j=divmod(n,512);width,indices=S.d['art'][block-1];sx,sy=j%(width//8)*8,j//(width//8)*8
   for row in range(8):indices[(sy+row)*width+sx:(sy+row)*width+sx+8]=p[row*8:row*8+8]
   used.add(n);changed_banks.add(block-1);imports.append(dict(source=[li,x,y,word],absolute=n,palette=pal))
  new=(pal<<12)|(n-S.d['header'][7+li]*512);imported[key]=new;out.append(new)
  assert tuple(mf.viewer.tile_pixels(S.d['art'],n,new))==p
 row=tuple(out);i=t.mt_index.get(row)
 if i is None:i=len(t.mt);t.mt.append(row);t.mt_index[row]=i
 return (c[0]&0xf000)|i
clear1=next(i for i in range(len(S.d['mt'])) if S.transparent(1,i) and S.transparent(2,i));clear=(clear1,0,0)
def idx(x,y):return y*W+x
def grass(x,y):
 c=original[0][idx(4+x%3,6+y%2)];assert c[1:]==(0,0);return c
# Move two actual authored assets with their collision, art and triggers, not replacement templates.
# Middle house plus yard clutter 11..15,9..16 -> 13..17,8..15; east crop plot two rows north.
for x0,y0,w,h,dx,dy in [(11,9,6,8,2,-1),(36,8,4,6,0,-2)]:
 src={(x,y) for x in range(x0,x0+w) for y in range(y0,y0+h)};dst={(x+dx,y+dy) for x,y in src}
 for x,y in dst-src:
  assert b.m.layers[0][idx(x,y)][1:]==(0,0),(x,y,b.m.layers[0][idx(x,y)])
  assert all(S.transparent(li,b.m.layers[li][idx(x,y)][0]&4095) for li in (1,2)),(x,y,'art')
 snap={(li,x,y):b.m.layers[li][idx(x,y)] for x,y in src for li in range(3)}
 for x,y in src:
  for li in range(3):b.m.layers[li][idx(x,y)]=grass(x,y) if li==0 else clear
 for x,y in src:
  for li in range(3):b.m.layers[li][idx(x+dx,y+dy)]=snap[li,x,y]
# Remove the inherited clipped left strip of adjacent prefab artwork; preserve its sack and house.
for y in range(10,14):
 assert b.m.layers[0][idx(13,y)][1:]==(0,0)
 b.m.layers[1][idx(13,y)]=clear
# Break the long straight upper road into local grassy verges. Do not edit any doors,
# props, or stair footprint. Keep a broad continuous east-west route behind the terrace.
for y,xs in [(16,range(1,5)),(16,range(10,13)),(16,range(23,25)),(16,range(28,30)),(17,range(1,4)),(17,range(11,14)),(17,range(28,31)),(17,range(38,41))]:
 for x in xs:
  if b.m.layers[0][idx(x,y)][1:]==(0,0) and all(S.transparent(li,b.m.layers[li][idx(x,y)][0]&4095) for li in (1,2)):
   b.m.layers[0][idx(x,y)]=grass(x,y)
# Elevate north physical ground 32px, without shifting its projected art; preserve bottom plaza exactly.
pre=[a.copy() for a in b.m.layers]
for y in range(3,20):
 for x in range(1,W-1):
  p,_,_=b.m.layers[0][idx(x,y)];_,beh,shape=pre[0][idx(x,y-2)];b.m.layers[0][idx(x,y)]=(p,beh,b.raised(shape,4))
for y in (1,2):
 for x in range(1,W-1):
  p,_,z=b.m.layers[0][idx(x,y)];b.m.layers[0][idx(x,y)]=(p,255,z)
stairs=[8,20,35];ey=19
b.op_terrace({'name':'farm_terrace'},(0,0,W,H),0,dict(height=4,edge_y=ey,x0=1,x1=W-1,stairs=stairs,treads=[0,1]),b.rng({'name':'farm_terrace'},0))
for y in (18,19):
 for x in range(1,W-1):
  if any(s<=x<s+2 for s in stairs):continue
  p=native_picture(0,9+x%2,3+y-18);_,beh,z=b.m.layers[0][idx(x,y)];b.m.layers[0][idx(x,y)]=(p,beh,z)
  for li in (1,2):b.m.layers[li][idx(x,y)]=clear
for sx in stairs:
 for y in range(16,20):
  for x in (sx,sx+1):
   p=native_picture(0,13+x-sx,1+y-16);_,beh,z=b.m.layers[0][idx(x,y)];b.m.layers[0][idx(x,y)]=(p,beh,z)
   for li in (1,2):b.m.layers[li][idx(x,y)]=(native_picture(li,13+x-sx,1+y-16),0,0)
# preserve all original door trigger multiplicities
oldtr=collections.Counter(c[1] for c in original[0] if 1<=c[1]<=239);newtr=collections.Counter(c[1] for c in b.m.layers[0] if 1<=c[1]<=239);assert oldtr==newtr,(oldtr,newtr)
entries=json.loads((R/'docs/round484-evidence/exterior-reach.json').read_text());old=next(r for r in entries if r['row']==273)['entries'];new=[]
for e in old:
 x,z=e['pixel'];i=int(e['name']);dy=32 if 2<=i<=4 else 0;dx=0
 if i==3:dx=32;dy-=16
 new.append(dict(id=i,x=(x+dx)//16,y=(z+dy)//16,pixel=[x+dx,z+dy],height=32 if dy else 0))
b.spec['entrances']=new;b.spec['settlement_review']=dict(entry_id=1,edge_exits=[])
fm=mf.FabMap(b);seen,_=sim.reach(fm,[(new[0]['x'],new[0]['y'])],strict=True); heights=collections.Counter(fm.cell(x,y)['shape_def'][1]*8 for x,y in seen if fm.cell(x,y)['shape_def'][0]&15==0)
report=mf.reachability(b);print('entries',new,'reach',report,'heights',heights,flush=True)
assert not report['settlement']['undeclared_open_edges'];assert not report['settlement']['unreachable_entrances'];assert not report['unreachable_triggers'];assert all((e['x'],e['y']) in seen for e in new)
# Exact layer offsets for this live map, including off-map storage.
raw=(P/'map.txt').read_text().splitlines();rows=[r.split() for r in raw[1:]]
for li in range(3):
 ox,oy=S.offs[li]
 for y in range(H):
  for x in range(W):
   if b.m.layers[li][idx(x,y)]!=original[li][idx(x,y)]:rows[y+oy][x+ox]=mf.hexcell(b.m.layers[li][idx(x,y)])
C=O/'candidate';C.mkdir(exist_ok=True)
(C/'map.txt').write_text(raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
for name,rows_,hex_ in [('metatiles.tsv',t.mt,True),('shapes.tsv',t.shapes,False)]:(C/name).write_text(mf.table_text((P/name).read_text().splitlines()[0],rows_,hex_))
for bank in changed_banks:
 name=f'tiles_{chr(97+bank)}.png';im=Image.open(P/name).copy();im.putdata(S.d['art'][bank][1]);im.save(C/name,bits=4)
(C/'report.json').write_text(json.dumps(dict(reach=report,heights=heights,entries=new,trigger_ids=oldtr,stairs=stairs,changes=[sum(a!=c for a,c in zip(original[i],b.m.layers[i])) for i in range(3)],findings=core.suspects(fm),imports=imports),indent=2)+'\n')
mf.render(b,path=O/'candidate.png');core.overlay(fm,scale=1).save(O/'candidate-collision.png')
