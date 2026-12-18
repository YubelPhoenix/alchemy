"""R491: preserve the upper temple precinct; add staggered, walkable retaining shoulders
and a deliberately framed south gateway using existing Parish-local native art.
Run from the recovered Ashfall root. Produces a detached Map Factory candidate only.
"""
import pathlib,sys,json,collections
R=pathlib.Path.cwd();O=R.parent/'round491';sys.path.insert(0,str(R/'tools/ashfall_devkit/map_factory'))
import mapfab as mf, assetforge as af, sim,core
S=mf.Source.get('map_editor_parishexterior');W,H=S.W,S.H
P=R/'games/tbs/src/map/map_editor_parishexterior'; original=[[S.cell(li,x,y) for y in range(H) for x in range(W)] for li in range(3)]
t=mf.Tables(S,existing=(S.d['mt'],S.d['shapes'])); b=mf.Builder.__new__(mf.Builder);b.primary=S;b.tables=t;b.composite=False;b.comp=None
b.spec=dict(label='ForsakenParishR491');b.m=mf.Model(W,H,t,[a[0] for a in original]);b.m.layers=[a.copy() for a in original];b.elev=0;b.seed=491
lib=O/'native.tsv';lib.write_text('prefab\tlocal_retaining\tmap_editor_parishexterior\t11\t13\t1\t2\tcliff,terrace\t\t0\n')
b.lib=mf.Library(str(lib),mixed=True)
clear=[None,20,160]
def idx(x,y):return y*W+x
def get(li,x,y):return b.m.layers[li][idx(x,y)]
def old(li,x,y):return original[li][idx(x,y)]
def put(li,x,y,c):b.m.layers[li][idx(x,y)]=c
def art(li,x,y,p):_,be,sh=get(li,x,y);put(li,x,y,(p,be,sh))
def ground(x,y,be,sh,p=None):a=get(0,x,y);put(0,x,y,(a[0] if p is None else p,be,sh))
def stamp(sx,sy,dx,dy,w,h,solid=False):
 for y in range(h):
  for x in range(w):
   for li in range(3):
    p,be,sh=old(li,sx+x,sy+y);put(li,dx+x,dy+y,(p,255 if solid and li==0 else be,sh))
# Complete native art donor receipts. A retaining wall and a fully composed tree module.
donors=[]
for n,org,w,h in [('retaining-rock',[11,13],1,2),('ochre-tree',[0,28],3,4),('olive-tree',[6,28],3,4),('lower-lantern',[21,15],1,2)]:
 donors.append(dict(name=n,review=af.donor_review(dict(source='map_editor_parishexterior',origin=org,w=w,h=h,cells=[],overhead=[]))))
(O/'donor-review.json').write_text(json.dumps(donors,indent=2))
# Western shoulder is extended two rows: it becomes a genuine raised platform rather
# than a decorative cliff. Leave the existing west stairs and upper well footprint.
# Retain the outer two columns as woodland, and a wall column on its eastern shoulder.
for x in range(0,7):
 for y in (13,14):
  ground(x,y,0 if 3<=x<=6 else 255,1,old(0,x,11 if y==13 else 12)[0] if x<=2 else (0x419e if x in (4,5,6) else 0x4337))
  for li in (1,2):art(li,x,y,clear[li])
 # The old lower tree at (3..5,15..17) is removed as a whole; the lowered face
 # takes its place. The complete existing tree style is reused in the southern grove.
 for y in (15,16):
  ground(x,y,255,0,old(0,11,13+y-15)[0]);
  for li in (1,2):art(li,x,y,clear[li])
for x in (3,4,5):
 art(0,x,17,0x8183);ground(x,17,0,0)
 for li in (1,2):art(li,x,17,clear[li])
# Actual Map Factory south terrace collision operation uses the authored edge.
b.op_terrace({'name':'west_court'},(0,0,W,H),0,dict(height=4,edge_y=16,x0=0,x1=7,stairs=[]),b.rng({'name':'west_court'},0))
# Central belvedere extends one row between the historic stairways. Retaining
# artwork steps down one row here; lower memorial lamps retain their full sprites
# and solid bases in front of the rock, not under or on the new upper plaza.
for x in range(10,16):
 ground(x,13,0,1,old(0,x,12)[0]);
 for li in (1,2):art(li,x,13,clear[li])
 for y in (14,15):
  ground(x,y,255,0,old(0,11,13+y-14)[0])
  # The lower lantern tops belong to the foreground of the retaining face.
  for li in (1,2):art(li,x,y,old(li,x,y)[0] if y==15 else clear[li])
b.op_terrace({'name':'central_belvedere'},(0,0,W,H),0,dict(height=4,edge_y=15,x0=10,x1=16,stairs=[]),b.rng({'name':'central_belvedere'},0))
# Move one of the twin upper lanterns to the new west well overlook, rather than
# adding another repetitive decoration. Its physical base is two rows south of
# the visible base on the 32-pixel platform.
for sy,dy in [(8,11),(9,12)]:
 for li in (1,2):art(li,4,dy,old(li,12,sy)[0]);art(li,12,sy,clear[li])
ground(12,11,0,1);ground(4,14,255,1)
# Southern belt: reconstruct complete native tree shapes rather than leave clipped
# bottom rows. Central road stays open only at the two intended exit columns.
stamp(0,28,12,28,3,4,True);stamp(6,28,22,28,3,4,True)
# Existing stone entry lanterns are repositioned one tile toward the gate; ground
# bases move with the complete upper/lower picture, keeping a two-cell avenue.
for sx,dx in [(15,16),(20,19)]:
 for y in (28,29):
  for li in (1,2):art(li,dx,y,old(li,sx,y)[0]);art(li,sx,y,clear[li])
 ground(sx,29,0,0);ground(dx,29,255,0,0x8183)
# Rock shoulders behind the lamps physically and visually seal the ordinary exit
# bypass. No trigger IDs or multiplicities change; the two-cell opening is declared.
for x in (15,16,19,20,21,25):
 for y in (30,31):
  ground(x,y,255,0,old(0,11,13+y-30)[0]);
  for li in (1,2):art(li,x,y,clear[li])
# The gateway now exits on its actual map boundary. Move (do not duplicate) the
# same two trigger records from row 30 to 31; spawn and world return stay exact.
for x in (17,18):
 ground(x,30,0,0);ground(x,31,1,0,0x419e)
# Protect original trigger multiplicity and exact entrance anchors.
oldtr=collections.Counter(c[1] for c in original[0] if 1<=c[1]<=239);newtr=collections.Counter(c[1] for c in b.m.layers[0] if 1<=c[1]<=239);assert oldtr==newtr,(oldtr,newtr)
oldentries=next(r for r in json.loads((R/'docs/round484-evidence/exterior-reach.json').read_text()) if r['town']=='Forsaken Parish')['entries'];new=[]
for e in oldentries:
 x,z=e['pixel'];new.append(dict(id=int(e['name']),x=x//16,y=z//16,pixel=[x,z],height=e['height']))
b.spec['entrances']=new;b.spec['settlement_review']=dict(entry_id=1,edge_exits=[dict(cell=[x,31],id=1) for x in (17,18)])
b.spec['npcs']=[dict(x=x,y=y) for x,y in [(12,16),(21,17),(8,16),(11,23)]]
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
(C/'report.json').write_text(json.dumps(dict(reach=report,strict_reached=len(seen),heights=heights,entries=new,trigger_ids=oldtr,changes=[sum(a!=c for a,c in zip(original[i],b.m.layers[i])) for i in range(3)],findings=core.suspects(fm)),indent=2)+'\n')
mf.render(b,path=O/'candidate.png');core.overlay(fm,scale=1).save(O/'candidate-collision.png')
assert report['status']=='passed';assert not report['settlement']['undeclared_open_edges'];assert not report['settlement']['unreachable_entrances'];assert not report['unreachable_triggers'];assert all((e['x'],e['y']) in seen for e in new)
