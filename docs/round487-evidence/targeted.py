"""R487 local capital design candidate based on the installed map, not a fresh generic town."""
import pathlib,sys,json,collections,re
R=pathlib.Path.cwd();O=R.parent/'round487';sys.path.insert(0,str(R/'tools/ashfall_devkit/map_factory'))
import mapfab as mf, assetforge as af, sim,core
S=mf.Source.get('fab_caer_vareth');D=mf.Source.get('map_119');W,H=S.W,S.H
P=R/'games/tbs/src/map/fab_caer_vareth'; original=mf.parse_grid((P/'map.txt').read_text(),W,H)
# Real Map Factory tables/model, seeded from live source. Native graphics untouched.
t=mf.Tables(S,existing=(S.d['mt'],S.d['shapes'])); b=mf.Builder.__new__(mf.Builder);b.primary=S;b.tables=t;b.composite=False;b.comp=None
b.spec=dict(label='CaerVarethR487Local'); b.m=mf.Model(W,H,t,[a[0] for a in original]);b.m.layers=[a.copy() for a in original];b.elev=0
b.lib=mf.Library(str(O/'capital-native.tsv'));b.seed=487
# Preserve current native art, including any existing animations/palette. Confirm donor cells resolve identically.
# Asset-safe palette-resolved import into unused native tile slots. Protect every
# tile referenced by every existing metatile and by native animation commands.
from PIL import Image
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
# Live inn is flush against the edge; move its complete physical and art footprint 4 cells east.
# Retain its exact exit ID and authored graphics. Clear old footprint with matching local grass.
# Shift from x1..4 to x5..8; a new local approach connects to original southern street.
clear1=next(i for i in range(len(S.d['mt'])) if S.transparent(1,i) and S.transparent(2,i))
clear=(clear1,0,0)
# x9..12, y26..29 are unoccupied open green; use their original local texture.
def idx(x,y):return y*W+x
def fill_ground(x,y):
 c=original[0][idx(9+(x%3),25+(y%3))]; assert c[1]==0 and c[2]==0,(x,y,c)
 return c
# The actual existing inn layers span x1..4, y25..33 inclusive. Check no existing targets in destination.
for y in range(25,34):
 for x in range(5,9):
  assert original[0][idx(x,y)][1]==0,(x,y,original[0][idx(x,y)])
  assert all(S.transparent(li,original[li][idx(x,y)][0]&4095) for li in (1,2)),(x,y,'overhead')
for y in range(25,34):
 for x in range(1,5):
  for li in range(3):
   b.m.layers[li][idx(x+4,y)]=original[li][idx(x,y)]
   b.m.layers[li][idx(x,y)]=fill_ground(x,y) if li==0 else clear
# Place cobble apron leading south from the relocated inn entry.
for y in (34,35):
 for x in (5,6,7):
  if b.m.layers[0][idx(x,y)][1]==0:b.m.layers[0][idx(x,y)]=original[0][idx(24,y)]
# Shift the entire north district's actor-space ground south two rows, leaving projected art fixed.
# The new 32-pixel elevation causes exactly the corresponding two-row visual projection.
# No old cell outside north tier is changed except terrace face, new inn footprint and approach.
for y in range(3,24):
 for x in range(1,W-1):
  p,_,_=b.m.layers[0][idx(x,y)]; _,beh,shape=original[0][idx(x,y-2)]
  # Map Factory's elevation-aware shape authoring (signed/pit sentinel rules).
  b.m.layers[0][idx(x,y)]=(p,beh,b.raised(shape,4))
# North wall remains visibly sealed. Hidden ground rows 1-2 cannot be traversed.
for y in (1,2):
 for x in range(1,W-1):
  p,_,z=b.m.layers[0][idx(x,y)];b.m.layers[0][idx(x,y)]=(p,255,z)
# Existing art at screen rows 22-23 is the new retaining face. Use checked native Tolbi cliff art;
# exact native 4-row stairways at three connections. The real Map Factory terrace op creates collision.
stairs=[10,24,40]; ey=23
# actual op establishes raised/lower transitions and slope shapes; no art because native compatible donor stamps below.
b.op_terrace({'name':'live_civic_terrace'},(0,0,W,H),0,dict(height=4,edge_y=ey,x0=1,x1=W-1,stairs=stairs,treads=[0,1]),b.rng({'name':'live_civic_terrace'},0))
for y in (22,23):
 for x in range(1,W-1):
  if any(s<=x<s+2 for s in stairs):continue
  # Native repeating continuous cliff segment (exact art match confirmed). 
  p=native_picture(0,22+x%2,7+y-22);_,beh,z=b.m.layers[0][idx(x,y)];b.m.layers[0][idx(x,y)]=(p,beh,z)
  for li in (1,2):b.m.layers[li][idx(x,y)]=clear
for sx in stairs:
 for y in range(20,24):
  for x in (sx,sx+1):
   p=native_picture(0,3+x-sx,7+y-20);_,beh,z=b.m.layers[0][idx(x,y)];b.m.layers[0][idx(x,y)]=(p,beh,z)
   for li in (1,2):
    p=native_picture(li,3+x-sx,7+y-20);b.m.layers[li][idx(x,y)]=(p,0,0)
# New door anchor contract, with original trigger IDs and exact interiors preserved.
entries=json.loads((R/'docs/round484-evidence/exterior-reach.json').read_text()); old=next(r for r in entries if r['row']==280)['entries']; new=[]
for e in old:
 x,z=e['pixel']; i=int(e['name']); dy=32 if 2<=i<=6 else 0; dx=64 if i==7 else 0
 new.append(dict(id=i,x=(x+dx)//16,y=(z+dy)//16,pixel=[x+dx,z+dy],height=32 if dy else 0))
b.spec['entrances']=new;b.spec['settlement_review']=dict(entry_id=1,edge_exits=[])
# Candidate-only proposed actor positions; not installing runtime code until scene and atmosphere reviewed.
fm=mf.FabMap(b); seen,_=sim.reach(fm,[(new[0]['x'],new[0]['y'])]);
heights=collections.Counter(fm.cell(x,y)['shape_def'][1]*8 for x,y in seen if fm.cell(x,y)['shape_def'][0]&15==0)
report=mf.reachability(b); print('entrances',new,'reachable',report,'heights',heights,flush=True)
assert not report['settlement']['undeclared_open_edges']
# Keep all trigger IDs, never create new route.
oldtr=collections.Counter(c[1] for c in original[0] if 1<=c[1]<=239);newtr=collections.Counter(c[1] for c in b.m.layers[0] if 1<=c[1]<=239); assert oldtr==newtr,(oldtr,newtr)
# Preserve original full grid, including off-map dynamic stash. Replace only changed local cells.
raw=(P/'map.txt').read_text().splitlines(); rows=[r.split() for r in raw[1:]]
for li in range(3):
 for y in range(H):
  for x in range(W):
   if b.m.layers[li][idx(x,y)]!=original[li][idx(x,y)]: rows[y+(H if li==2 else 0)][x+(W if li==1 else 0)]=mf.hexcell(b.m.layers[li][idx(x,y)])
C=O/'capital-live-candidate';C.mkdir(exist_ok=True)
(C/'map.txt').write_text(raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
for name,rows_,hex_ in [('metatiles.tsv',t.mt,True),('shapes.tsv',t.shapes,False)]: (C/name).write_text(mf.table_text((P/name).read_text().splitlines()[0],rows_,hex_))
for bank in changed_banks:
 name=f'tiles_{chr(97+bank)}.png';im=Image.open(P/name).copy();im.putdata(S.d['art'][bank][1]);im.save(C/name,bits=4)
(C/'asset-imports.json').write_text(json.dumps(imports,indent=2)+'\n')
(C/'report.json').write_text(json.dumps(dict(reach=report,heights=heights,entries=new,trigger_ids=oldtr,relocated_inn=dict(from_rect=[1,25,4,9],to_rect=[5,25,4,9],return_anchor=new[6]),stairs=stairs,changes=[sum(a!=c for a,c in zip(original[i],b.m.layers[i])) for i in range(3)],findings=core.suspects(fm)),indent=2)+'\n')
mf.render(b,path=O/'capital-live-candidate.png');core.overlay(fm,scale=1).save(O/'capital-live-collision.png')
