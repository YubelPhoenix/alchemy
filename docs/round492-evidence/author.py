import pathlib,sys,json,collections
R=pathlib.Path.cwd();O=R.parent/'round492';sys.path[:0]=[str(R/'tools/ashfall_devkit/map_factory'),str(R/'tools/qa/collision')]
import mapfab as mf,assetforge as af,core,sim,townforge
S=mf.Source.get('alderwatch/exterior');W,H=S.W,S.H;P=R/'games/tbs/src/map/alderwatch/exterior'
original=[[S.cell(li,x,y) for y in range(H) for x in range(W)] for li in range(3)]
t=mf.Tables(S,existing=(S.d['mt'],S.d['shapes']));b=mf.Builder.__new__(mf.Builder);b.primary=S;b.tables=t;b.composite=False;b.comp=None;b.spec=dict(label='AlderwatchR492');b.m=mf.Model(W,H,t,[a[0] for a in original]);b.m.layers=[a.copy() for a in original];b.elev=0;b.seed=492
lib=O/'native.tsv';lib.write_text('prefab\trock\talderwatch/exterior\t6\t4\t1\t2\tcliff,terrace\t\t0\nprefab\tstairs\talderwatch/exterior\t19\t38\t2\t1\tstairs,terrace\t\t0\n');b.lib=mf.Library(str(lib),mixed=True)
def idx(x,y):return y*W+x
def old(li,x,y):return original[li][idx(x,y)]
def get(li,x,y):return b.m.layers[li][idx(x,y)]
def put(li,x,y,c):b.m.layers[li][idx(x,y)]=c
def art(li,x,y,p):_,be,sh=get(li,x,y);put(li,x,y,(p,be,sh))
def ground(x,y,be,sh,p=None):a=get(0,x,y);put(0,x,y,(a[0] if p is None else p,be,sh))
def stamp_art(sx,sy,dx,dy,w,h):
 for y in range(h):
  for x in range(w):
   for li in range(3):art(li,dx+x,dy+y,old(li,sx+x,sy+y)[0])
# Terrain-specific native assets. No tileset or palette conversion.
donors=[]
for n,org,w,h in [('rock-face',[6,4],1,2),('gate-stair',[19,38],2,1),('red-maple',[1,32],5,4),('flowering-sapling',[7,33],3,4)]:
 donors.append(dict(name=n,review=af.donor_review(dict(source='alderwatch/exterior',origin=org,w=w,h=h,cells=[],overhead=[]))))
(O/'donor-review.json').write_text(json.dumps(donors,indent=2))
# A distinct western raised woodland garden, outside all existing scripted actors,
# entrance/exit triggers and service buildings. Open lower bypass on row 36/37.
for y in range(28,36):
 for x in range(1,10):
  for li in range(3):art(li,x,y,0x0017 if li==0 else 1)
for y in range(30,36):
 for x in range(1,10):ground(x,y,0 if 2<=x<=8 and y>=31 else 255,1)
# The north and east are visually enclosed with original rocky side contours.
# Retain the north approach and outside eastern lower lane unchanged.
for x in range(1,10):
 ground(x,28,255,0);ground(x,29,255,0)
# Native northwest cliff corner and east-facing rock edge at the upper bank.
stamp_art(1,28,1,28,4,3)
for y in range(28,34):
 stamp_art(12,4 if y<33 else 5,9,y,1,1)
# Move existing red maple intact to the high woodland; smaller native sapling
# replaces the overcrowded blue tree beside the southern cottage.
stamp_art(1,32,1,28,5,4)
stamp_art(7,33,6,28,3,4)
# Tree trunk footprint is shifted two cells south of the artwork at 32 px.
for x,y in [(2,32),(3,32),(4,32),(3,33),(7,32),(8,32),(7,33)]:ground(x,y,255,1)
# Real Map Factory terrace operation, with two native timber stair columns.
b.op_terrace({'name':'woodland_garden'},(0,0,W,H),0,dict(height=4,edge_y=35,x0=1,x1=10,stairs=[5],treads=[0,1]),b.rng({'name':'woodland_garden'},0))
for x in range(1,10):
 if x in (5,6):continue
 for y in (34,35):stamp_art(6,4+y-34,x,y,1,1)
# Two rows of native tread artwork and a grass landing below the raised grove.
for y in (34,35):stamp_art(19,38,5,y,2,1)
for x in range(1,10):
 for li in range(3):art(li,x,36,0x0017 if li==0 else 1)
 ground(x,36,0,0)
for x in (5,6):
 ground(x,36,0,0,old(0,19,37)[0]);ground(x,37,0,0,old(0,19,37)[0]);
 for y in (36,37):
  for li in (1,2):art(li,x,y,1)
# Keep all trigger cells and exact existing entrance coordinates.
oldtr=collections.Counter(c[1] for c in original[0] if 1<=c[1]<=239);newtr=collections.Counter(c[1] for c in b.m.layers[0] if 1<=c[1]<=239);assert oldtr==newtr,(oldtr,newtr)
entries=[]
for i,e in enumerate(next(r for r in json.loads((R/'docs/round484-evidence/exterior-reach.json').read_text()) if r['row']==196)['entries'],1):
 x,z=e['pixel'];entries.append(dict(id=i,x=x//16,y=z//16,pixel=[x,z],height=e['height']))
b.spec['entrances']=entries;b.spec['settlement_review']=dict(entry_id=1,edge_exits=[dict(cell=[x,40],id=1) for x in (19,20)])
fm=mf.FabMap(b);seen,_=sim.reach(fm,[(19,39)],strict=True); heights=collections.Counter(fm.cell(x,y)['shape_def'][1]*8 for x,y in seen if fm.cell(x,y)['shape_def'][0]&15==0)
report=mf.reachability(b); print('reach',report,'heights',heights,flush=True)
C=O/'candidate';C.mkdir(exist_ok=True);raw=(P/'map.txt').read_text().splitlines();rows=[r.split() for r in raw[1:]]
for li in range(3):
 ox,oy=S.offs[li]
 for y in range(H):
  for x in range(W):
   if get(li,x,y)!=original[li][idx(x,y)]:rows[y+oy][x+ox]=mf.hexcell(get(li,x,y))
(C/'map.txt').write_text(raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
for name,rows_,hex_ in [('metatiles.tsv',t.mt,True),('shapes.tsv',t.shapes,False)]:(C/name).write_text(mf.table_text((P/name).read_text().splitlines()[0],rows_,hex_))
(C/'report.json').write_text(json.dumps(dict(reach=report,heights=heights,entries=entries,trigger_ids=oldtr,changes=[sum(a!=c for a,c in zip(original[i],b.m.layers[i])) for i in range(3)],findings=core.suspects(fm)),indent=2)+'\n')
mf.render(b,path=O/'candidate.png');core.overlay(fm,scale=1).save(O/'candidate-collision.png')
assert report['status']=='passed' and not report['settlement']['undeclared_open_edges'] and not report['settlement']['unreachable_entrances'] and not report['unreachable_triggers'];assert heights[32]>0
