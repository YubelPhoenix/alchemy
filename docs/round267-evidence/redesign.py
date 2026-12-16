"""Compact Caer Vareth candidate; actual Townforge/Map Factory/Assetforge. Detached only."""
import sys,json,copy,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,townforge,assetforge,sim,ashcol,core
from PIL import Image,ImageChops
D=Path(__file__).resolve().parent;P=Path(sys.argv[1]).resolve();P.mkdir(parents=True,exist_ok=True)
W,H=40,34
lib=(ROOT/'docs/round266-evidence/capital.tsv').read_text()+'\nprefab\tcliff\tmap_093\t9\t6\t2\t3\tcliff,terrace\t\t0\nprefab\tstairs\tmap_093\t12\t6\t4\t3\tstairs,terrace\t\t0\n'
(P/'capital.tsv').write_text(lib)
t=dict(id='caer_vareth',label='CaerVareth',size=[W,H],seed=267,library=str(P/'capital.tsv'),ground='grass',districts=[dict(name='royal',kind='residential',buildings=['tolbi_dome','tolbi_house_b','tolbi_house']),dict(name='market',kind='commercial',buildings=['tolbi_inn','tolbi_shop','tolbi_cottage'])],terrace=dict(height=4,cliff='cliff',stairs='stairs',treads=[1,2]),npcs=0)
# Actual Townforge architecture and terrace generator; retain its native stair and retaining wall contract.
plan=townforge.Plan(t).build();(P/'townforge-generated.json').write_text(json.dumps(plan.exterior_spec(),indent=2));terrace=copy.deepcopy(next(o for sec in plan.sections for o in sec['ops'] if o['op']=='terrace'));terrace.update(edge_y=12,stairs=[7,21,34],x0=1,x1=W-1)
# Fixed identities: layout authored as overlapping-depth neighborhoods rather than automatic parallel rows.
places=[(2,'tolbi_dome',13,4),(3,'tolbi_house_b',2,3),(4,'tolbi_house',23,5),(6,'tolbi_dome',32,3),(5,'tolbi_cottage',24,15),(7,'tolbi_inn',2,17),(8,'tolbi_shop',10,21),(9,'tolbi_house_b',32,22),(10,'tolbi_dome',20,24)]
entr=[dict(id=1,x=5,y=H-2)];upper=[];lower=[];reserved=set();road=set()
for i,n,x,y in places:
 dx,dy=plan.prefab_door(n);w,h=plan.lib.prefabs[n]['rect'][2:];entr.append(dict(id=i,x=x+dx,y=y+dy+1));(upper if y<13 else lower).append(dict(op='place',prefab=n,at=[x,y],door=i));reserved.update((a,b) for a in range(x,x+w) for b in range(y,y+h))
print('entrances',entr,flush=True)
# Use native seamless civic terrain (not old bordered ground); paths use real Map Factory path operations.
def path(points,width=2):return dict(op='path',terrain='cobble',points=points,width=width,wobble=0)
def patch(x,y,w,h):return dict(op='fill',terrain='cobble',rect=[x,y,w,h])
# reserve royal walkways across the terrace, and routes through lower market/residential blocks
up=[dict(op='fill',terrain='grass'),path([[3,11],[37,11]]),path([[8,11],[8,12]]),path([[22,11],[22,12]]),path([[35,11],[35,12]])]
for e in entr:
 if e['id'] in (2,3,4,6):up.append(path([[e['x'],e['y']],[e['x'],11]],1))
up+=upper+[terrace]
lo=[dict(op='fill',terrain='grass',rect=[0,13,W,H-13]),path([[5,32],[5,29],[8,29],[8,16],[8,13]]),path([[8,16],[16,16],[16,18],[22,18],[22,13]]),path([[22,18],[28,18],[28,13],[35,13]]),path([[37,13],[37,29],[29,29]]),path([[16,18],[16,30],[29,30],[29,28],[35,28]]),path([[29,30],[29,32],[5,32]]),patch(10,14,9,5),patch(18,19,5,4)]
for e in entr:
 if e['id'] in (5,7,8,9,10):
  x,y=e['x'],e['y']; target={5:(29,23),7:(8,27),8:(16,30),9:(29,30),10:(29,31)}[e['id']];lo.append(path([[x,y],list(target)],1))
lo+=lower+[dict(op='overlay',prefab='af_alder_planting_bed',at=[29,14],layers=[1],floor_only=False),dict(op='overlay',prefab='af_clean_fence',at=[33,14],layers=[1],floor_only=False),dict(op='place',prefab='fountain',at=[18,18]),dict(op='place',prefab='market_produce',at=[10,14]),dict(op='place',prefab='market_crockery',at=[14,14]),dict(op='place',prefab='jar_pair',at=[16,24])]
for n,x,y in [('fountain',18,18),('market_produce',10,14),('market_crockery',14,14),('jar_pair',16,24)]:
 w,h=plan.lib.prefabs[n]['rect'][2:];reserved.update((a,b) for a in range(x,x+w) for b in range(y,y+h))
ald=mapfab.Source.get('alderwatch/exterior')
foot=[(x,y) for y in range(7) for x in range(7) if ald.cell(0,21+x,27+y)[1]==255 and not ald.transparent(1,ald.cell(1,21+x,27+y)[0]&4095)]+[(4,0)]
for dx,dy in foot:lo.append(dict(op='stash',at=[29+dx,14+dy],cells=[[[255,0]]]))
reserved.update((x,y) for x in range(29,36) for y in range(14,21))
# Perimeter uses complete native cliff and arch; retain only explicit south gate.
edge=[]
for y in range(H):
 for x in range(W):
  if x in (0,W-1) or y in (0,H-1):
   if (x,y) not in ((5,H-1),(6,H-1)):edge.append(dict(op='place',prefab='bank_face_'+('abcd'[(x+y)%4]),at=[x,y]));edge.append(dict(op='stash',at=[x,y],cells=[['wall']]))
edge += [dict(op='place',prefab='gate_arch',at=[4,H-4]),dict(op='stash',at=[4,H-4],cells=[[[255,0],[0,0],[0,0],[255,0]],[[255,0],[0,0],[0,0],[255,0]],[[0,0],[0,0],[0,0],[0,0]]]),dict(op='exit',id=1,rect=[5,H-1,2,1])]
# Candidate actor positions only; production anchors deliberately untouched.
npcs=[dict(x=x,y=y) for x,y in [(10,11),(18,11),(29,10),(7,20),(13,19),(24,22),(30,24),(35,30),(19,31),(6,30),(25,14),(15,26)]]
s=dict(id='caer_vareth',label='CaerVareth',size=[W,H],seed=267,library=str(P/'capital.tsv'),tileset='map_119',composite=True,note='Detached compact terraced candidate; preserve IDs, no world routing or source installation.',entrances=sorted(entr,key=lambda e:e['id']),npcs=npcs,sections=[dict(name='base',ops=[dict(op='fill',terrain='grass')]),dict(name='royal_terrace',rect=[0,0,W,13],elevation=4,ops=up),dict(name='market_and_residences',rect=[0,13,W,H-13],ops=lo),dict(name='perimeter',ops=edge)])
(P/'base.json').write_text(json.dumps(s,indent=2));b=mapfab.Builder(s);b.build();mapfab.render(b,path=P/'base.png');seen,_=sim.reach(mapfab.FabMap(b),[(5,H-2)]);print('reach',len(seen),'missing doors',[e for e in entr if (e['x'],e['y']) not in seen],flush=True)
print('shape stats',collections.Counter(b.tables.shapes[c[2]] for c in b.m.layers[0]),flush=True)
assert all((e['x'],e['y']) in seen for e in entr)
assert seen & {(x,y) for x in range(W) for y in range(H) if x in (0,W-1) or y in (0,H-1)}=={(5,H-1),(6,H-1)}
# Keep both staircase throats, routes, actor approaches and all complete building/art rectangles protected.
for e in entr+npcs:
 reserved.update((e['x']+a,e['y']+c) for a in range(-1,2) for c in range(-1,2))
anchor_reserved=set(reserved)
for x,y in seen:
 k=y*W+x;p,beh,z=b.m.layers[0][k]
 if y<14 or beh!=0 or b.tables.shapes[z]!=(0,0,0,0) or any(b.m.layers[l][k][0]!=b.fill[l][0] for l in (1,2)):reserved.add((x,y))
# Actual map factory ownership records locate the path, not a second hand-built grid.
for x,y in seen:
 k=y*W+x;own=b.m.owner[k]
 if own and own[-1]=='cobble':road.add((x,y))
props={}
DONS=[('complete_palm','map_119',12,7,3,4,[(1,3)],[1,2]),('kalay_well','map_093',28,16,2,2,[(0,0),(1,0),(0,1),(1,1)],[1,2]),('kalay_blossom','map_093',21,19,1,1,[(0,0)],[1,2]),('bilibin_shrub','map_031',0,27,1,1,[(0,0)],[1,2]),('tolbi_urn','map_119',26,24,1,1,[(0,0)],[1,2]),('tolbi_pot_gold','map_119',34,10,1,1,[(0,0)],[1,2]),('alder_herbs','alderwatch/exterior',4,7,1,1,[(0,0)],[1]),('alder_hedge','alderwatch/exterior',3,7,1,1,[(0,0)],[1])]
for name,ref,x,y,w,h,foot,layers in DONS:
 src=mapfab.Source.get(ref);art={(dx,dy) for dx in range(w) for dy in range(h) if any(not src.transparent(l,src.cell(l,x+dx,y+dy)[0]&4095) for l in layers)};assert art>=set(foot)
 props[name]=dict(name=name,source=ref,origin=(x,y),cells=foot,overhead=sorted(art-set(foot)),w=w,h=h,uses=1,layers=layers)
# A compact terrace can still support foliage in the spaces between houses. Overlay whole native objects at screen coordinates; reserve the raised ground footprint.
upperfol=[]
for xx,yy in [(8,2),(9,5),(19,2),(28,2),(28,5)]:
 # top of canopy is drawn 2 rows north of ground; only clear full rectangles are permitted
 p=props['complete_palm']; footprint={(xx+dx,yy+dy) for dx,dy in p['cells']+p['overhead']}; ground={(x,y+2) for x,y in footprint}
 if all(0<x<W-1 and 0<y<10 and b.m.layers[2][y*W+x][0]==b.fill[2][0] and b.m.layers[1][y*W+x][0]==b.fill[1][0] for x,y in footprint) and all((x,y) in seen and (x,y) not in anchor_reserved for x,y in ground):
  upperfol.append(dict(op='overlay',prefab='af_complete_palm',at=[xx,yy],layers=[1,2],floor_only=False));upperfol.append(dict(op='stash',at=[xx+1,yy+5],cells=[[[255,4]]]))
s['sections'][-1]['ops']+=upperfol
print('upper foliage placements',len(upperfol)//2,flush=True)
# Upper reservation includes all terrace cells for Assetforge; check explicitly rather than treating raised floor as flat.
# Direct selected furnishing districts, with paths reserved: front court, service area, cottage gardens, residential well.
zones=[('western_grove',(1,13,7,4),['complete_palm','bilibin_shrub','kalay_blossom'],3),('market_service',(9,17,8,4),['tolbi_urn','tolbi_pot_gold','bilibin_shrub'],4),('cottage_verge',(23,13,10,9),['complete_palm','bilibin_shrub','alder_hedge'],4),('east_garden',(29,14,10,7),['complete_palm','alder_herbs','kalay_blossom'],5),('family_well',(25,24,7,8),['kalay_well','bilibin_shrub','kalay_blossom'],3),('gate_grove',(1,26,10,7),['complete_palm','bilibin_shrub','alder_hedge'],4),('residential_garden',(17,24,5,9),['complete_palm','bilibin_shrub','kalay_blossom'],3),('east_yards',(30,27,9,6),['complete_palm','tolbi_urn','alder_herbs','kalay_blossom'],4),('western_market_edge',(1,13,10,16),['complete_palm','bilibin_shrub'],4),('central_garden',(17,13,8,8),['complete_palm','kalay_blossom','bilibin_shrub'],4)]
# Furnish during Map Factory build, before composite finalize. Export ordinary overlay + explicit floor-safe collision ops.
outops=[];records=[];floor=set(seen);taken=set()
class FurnishingBuilder(mapfab.Builder):
 def op_exit(self,sec,rect,i,op,rng):
  super().op_exit(sec,rect,i,op,rng)
  global floor
  for j,(zone,(x,y,w,h),names,count) in enumerate(zones):
   outside={(a,c) for a,c in floor if not (x<=a<x+w and y<=c<y+h)}
   before=list(self.m.layers[0]);old=[list(a) for a in self.m.layers]
   placed=[]
   # The clearance ring may touch a public lane, but art and collision must not occupy it.
   for attempt in range(count):
    options=[]
    for name in names:
     prop=props[name]
     for xx,yy in assetforge.sites(prop,floor,outside|taken):
      art={(xx+dx,yy+dy) for dx,dy in prop['cells']+prop['overhead']}
      if art & (reserved|road|taken):continue
      options.append((name,xx,yy))
    if not options:break
    import random
    name,xx,yy=random.Random(26700+j*100+attempt).choice(options);prop=props[name]
    need={(xx+dx+a,yy+dy+c) for dx,dy in prop['cells'] for a in (-1,0,1) for c in (-1,0,1)}|{(xx+dx,yy+dy) for dx,dy in prop['overhead']}
    q,floor=assetforge.furnish(self,[prop],floor,count=1,seed=267+j+attempt,reserved=(floor-need)|outside|taken,owner=('assetforge',j,zone))
    if not q:break
    placed+=q
    taken.update((xx+dx+a,yy+dy+c) for dx,dy in prop['cells']+prop['overhead'] for a in (-1,0,1) for c in (-1,0,1))
   for q in placed:
    p=next(props[n] for n in names if props[n]['source']==q['source'] and props[n]['origin']==tuple(q['origin']));xx,yy=q['at']
    for dx,dy in p['cells']:
     k=(yy+dy)*W+xx+dx;self.m.layers[0][k]=(before[k][0],255,self.tables.shape((0,0,0,0)))
    for dx,dy in p['cells']+p['overhead']:
     k=(yy+dy)*W+xx+dx
     for li in (1,2):
      if li not in p['layers']:self.m.layers[li][k]=old[li][k]
     taken.update((xx+dx+a,yy+dy+c) for a in (-1,0,1) for c in (-1,0,1))
    records.append(dict(q,name=p['name'],zone=zone))
    outops.append(dict(op='overlay',prefab='af_'+p['name'],at=list(q['at']),layers=p['layers'],floor_only=False))
    for dx,dy in p['cells']:outops.append(dict(op='stash',at=[xx+dx,yy+dy],cells=[[[255,0]]]))
   print(zone,len(placed),flush=True)
a=FurnishingBuilder(s);a.build();mapfab.render(a,path=P/'assetforge-direct.png');s['sections'][-1]['ops']+=outops
(P/'candidate.json').write_text(json.dumps(s,indent=2));c=mapfab.Builder(s);c.build();mapfab.render(c,path=P/'candidate.png');fm=mapfab.FabMap(c);seen,_=sim.reach(fm,[(5,H-2)]);edgecells={(x,y) for x in range(W) for y in range(H) if x in (0,W-1) or y in (0,H-1)}
assert seen&edgecells=={(5,H-1),(6,H-1)};assert all((e['x'],e['y']) in seen for e in entr)
same=ImageChops.difference(Image.open(P/'assetforge-direct.png'),Image.open(P/'candidate.png')).getbbox() is None
f,_=ashcol.audit(fm);core.overlay(fm,.28,1,False,None,{(i['gx'],i['gz']):(255,140,0) for i in f}).save(P/'collision.png');(P/'ashcol.json').write_text(json.dumps(f,indent=2));r=dict(status='detached static',size=[W,H],footprint_reduction=round(1-W*H/(52*38),3),entrances=entr,reachability=mapfab.reachability(c),composition=mapfab.composition(c),composite_budget=mapfab.composite_budget(c),static_ashcol_candidates=len(f),assetforge_placements=records,assetforge_recipe_pixel_identical=same,reachable_edge=sorted(seen&edgecells));(P/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
