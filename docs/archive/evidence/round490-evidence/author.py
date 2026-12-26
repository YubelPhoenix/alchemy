import pathlib,sys,json,collections
R=pathlib.Path.cwd();O=R.parent/'round490';sys.path.insert(0,str(R/'tools/ashfall_devkit/map_factory'))
import mapfab as mf, assetforge as af, townforge as tf, sim,core
S=mf.Source.get('map_editor_veilrestexterior');D=mf.Source.get('map_031');W,H=S.W,S.H
P=R/'games/tbs/src/map/map_editor_veilrestexterior'; original=[[S.cell(li,x,y) for y in range(H) for x in range(W)] for li in range(3)]
assert S.d['art']==D.d['art'] and S.d['header'][7:10]==D.d['header'][7:10]
t=mf.Tables(S,existing=(S.d['mt'],S.d['shapes'])); b=mf.Builder.__new__(mf.Builder);b.primary=S;b.tables=t;b.composite=False;b.comp=None
b.spec=dict(label='VeilrestR490Local');b.m=mf.Model(W,H,t,[a[0] for a in original]);b.m.layers=[a.copy() for a in original];b.elev=0;b.seed=490
lib=O/'native.tsv';lib.write_text((R/'tools/ashfall_devkit/map_factory/prefabs/eldermere.tsv').read_text()+'\nprefab\tstairs\tmap_031\t13\t1\t2\t4\tstairs,terrace\t\t0\n');b.lib=mf.Library(str(lib),mixed=True)
plan=tf.Plan(json.loads((R/'docs/maritime-redevelopment/round218/eldermere-town.json').read_text()));plan.layout()
(O/'donor-review.json').write_text(json.dumps(af.donor_review(dict(source='map_031',origin=[13,1],w=2,h=4,cells=[],overhead=[])),indent=2))
clear1=next(i for i in range(len(S.d['mt'])) if S.transparent(1,i) and S.transparent(2,i));clear=(clear1,0,0)
def idx(x,y):return y*W+x
def grass(x,y):return (0x8003,0,0)
def put(li,x,y,c):b.m.layers[li][idx(x,y)]=c
def get(li,x,y):return b.m.layers[li][idx(x,y)]
def native_picture(li,x,y):
 c=D.cell(li,x,y)
 if li and D.transparent(li,c[0]&4095):return clear1
 # same shared art and palette indexing; use local palette so atmosphere remains intact
 row=tuple(D.d['mt'][c[0]&4095]);i=t.mt_index.get(row)
 if i is None:i=len(t.mt);t.mt.append(row);t.mt_index[row]=i
 return (c[0]&0xf000)|i
# Reposition western house + nearby urn, and the central tall cottage, one row north.
for x0,y0,w,h,dx,dy in [(5,6,5,8,0,-1),(15,4,4,7,0,-1),(22,6,5,5,0,-1)]:
 src={(x,y) for x in range(x0,x0+w) for y in range(y0,y0+h)};dst={(x+dx,y+dy) for x,y in src}
 for x,y in dst-src:
  assert get(0,x,y)[1] in (0,255),(x,y,'art',get(0,x,y))
  if any(not S.transparent(li,get(li,x,y)[0]&4095) for li in (1,2)):
   assert y==5 and x in (5,7,8),(x,y,'unreviewed art')
   # These isolated grass tufts are replaced by the cottage footprint, not clipped tree modules.
 snap={(li,x,y):get(li,x,y) for x,y in src for li in range(3)}
 for x,y in src:
  for li in range(3):put(li,x,y,grass(x,y) if li==0 else clear)
 for x,y in src:
  for li in range(3):put(li,x+dx,y+dy,snap[li,x,y])
# Raised upper settlement with irregular retaining line, preserves all lower quest markers.
# Shift two jars from the stair landing into the clear northern side lane.
for x,y,nx,ny in [(19,10,19,8),(20,10,20,8)]:
 assert get(0,nx,ny)[1]==0
 for li in range(3):
  put(li,nx,ny,get(li,x,y));put(li,x,y,grass(x,y) if li==0 else clear)
pre=[a.copy() for a in b.m.layers];sections=[(1,13,16,[10]),(13,19,13,[]),(19,W-1,14,[19])]
for x0,x1,ey,stairs in sections:
 for y in range(3,ey+1):
  for x in range(x0,x1):
   p,_,_=get(0,x,y);_,beh,shape=pre[0][idx(x,y-2)];put(0,x,y,(p,beh,b.raised(shape,4)))
 for y in (1,2):
  for x in range(x0,x1):
   p,_,z=get(0,x,y);put(0,x,y,(p,255,z))
 b.op_terrace({'name':'wooded_hillside'},(0,0,W,H),0,dict(height=4,edge_y=ey,x0=x0,x1=x1,stairs=stairs,treads=[0,1]),b.rng({'name':'wooded_hillside'},0))
 for y in (ey-1,ey):
  for x in range(x0,x1):
   if any(s<=x<s+2 for s in stairs):continue
   p=native_picture(0,9+x%2,3+y-ey+1);_,beh,z=get(0,x,y);put(0,x,y,(p,beh,z))
   for li in (1,2):
    if not (x<=3 and ey==16):put(li,x,y,clear)
 for sx in stairs:
  for y in range(ey-3,ey+1):
   for x in (sx,sx+1):
    p=native_picture(0,13+x-sx,1+y-ey+3);_,beh,z=get(0,x,y);put(0,x,y,(p,beh,z))
    for li in (1,2):put(li,x,y,(native_picture(li,13+x-sx,1+y-ey+3),0,0))
# Complete the forest at both sides of the intended three-cell south exit,
# preserving the central approach. Copy existing south woodland modules.
for x in list(range(12,15))+list(range(18,23)):
 for y in range(27,30):
  for li in range(3):
   c=original[li][idx(5+(x-12)%3,y)]
   put(li,x,y,c if li else (c[0],255,c[2]))
# Preserve original exit and close every ordinary boundary cell. Existing woodland
# perimeter art is kept; add visible native rocky face on exposed grass only.
for y in range(H):
 for x in range(W):
  if x not in (0,W-1) and y not in (0,H-1):continue
  p,beh,z=get(0,x,y)
  if beh==1:continue
  if beh!=255:
   if all(S.transparent(li,get(li,x,y)[0]&4095) for li in (1,2)):
    p=native_picture(0,9+x%2,3+y%2)
   put(0,x,y,(p,255,z))
oldtr=collections.Counter(c[1] for c in original[0] if 1<=c[1]<=239);newtr=collections.Counter(c[1] for c in b.m.layers[0] if 1<=c[1]<=239);assert oldtr==newtr,(oldtr,newtr)
old=next(r for r in json.loads((R/'docs/round484-evidence/exterior-reach.json').read_text()) if r['row']==232)['entries'];new=[]
for e in old:
 x,z=e['pixel'];i=int(e['name']);dy={2:16,3:16,5:16}.get(i,0)
 new.append(dict(id=i,x=x//16,y=(z+dy)//16,pixel=[x,z+dy],height=32 if dy else 0))
b.spec['entrances']=new;b.spec['settlement_review']=dict(entry_id=1,edge_exits=[dict(cell=[x,29],id=1) for x in (15,16,17)])
fm=mf.FabMap(b);seen,_=sim.reach(fm,[(new[0]['x'],new[0]['y'])],strict=True); heights=collections.Counter(fm.cell(x,y)['shape_def'][1]*8 for x,y in seen if fm.cell(x,y)['shape_def'][0]&15==0)
report=mf.reachability(b);print('entries',new,'reach',report,'heights',heights,flush=True)
C=O/'candidate';C.mkdir(exist_ok=True)
raw=(P/'map.txt').read_text().splitlines();rows=[r.split() for r in raw[1:]]
for li in range(3):
 ox,oy=S.offs[li]
 for y in range(H):
  for x in range(W):
   if get(li,x,y)!=original[li][idx(x,y)]:rows[y+oy][x+ox]=mf.hexcell(get(li,x,y))
(C/'map.txt').write_text(raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
for name,rows_,hex_ in [('metatiles.tsv',t.mt,True),('shapes.tsv',t.shapes,False)]:(C/name).write_text(mf.table_text((P/name).read_text().splitlines()[0],rows_,hex_))
(C/'report.json').write_text(json.dumps(dict(reach=report,heights=heights,entries=new,trigger_ids=oldtr,sections=sections,changes=[sum(a!=c for a,c in zip(original[i],b.m.layers[i])) for i in range(3)],findings=core.suspects(fm)),indent=2)+'\n')
mf.render(b,path=O/'candidate.png');core.overlay(fm,scale=1).save(O/'candidate-collision.png')
assert not report['settlement']['undeclared_open_edges'];assert not report['settlement']['unreachable_entrances'];assert not report['unreachable_triggers'];assert all((e['x'],e['y']) in seen for e in new)
