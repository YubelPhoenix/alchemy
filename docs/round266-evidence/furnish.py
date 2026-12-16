"""Detached furnished capital. Uses Claude's actual Assetforge.furnish on current layout.
Build reproducible Map Factory recipe using chosen full source prop artwork and flat solid footprint;
Assetforge's unrebased donor ground is deliberately not retained. No production edits.
"""
import collections,copy,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,assetforge,sim,ashcol,core
from PIL import Image,ImageDraw
P=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT/'out/round266-furnishing'; P.mkdir(parents=True,exist_ok=True); BASE=ROOT/'docs/round265-evidence';s=json.loads((BASE/'candidate.json').read_text());W,H=s['size'];s['library']=str(BASE/'capital.tsv')
# Replace repetitive palms at planned gardens with coherent, larger landscape groups.
remove={(16,4),(19,5),(25,4),(19,23),(31,23),(35,21),(45,21),(47,25)}
trunks={(x+1,y+3) for x,y in remove}
s['sections'][0]['ops']=[o for o in s['sections'][0]['ops'] if not (o.get('prefab')=='full_palm' and tuple(o['at']) in remove) and not (o['op']=='stash' and tuple(o['at']) in trunks and o['cells']==[['wall']])]
# First, inspect full native upper-layer object art; only these curated rectangles are allowed.
# Blocked footprint is intentionally flat and solid, not inherited donor elevation or native event ID.
D=[('tolbi_urn','map_119',26,24,1,1,[(0,0)]),('tolbi_pot_gold','map_119',34,10,1,1,[(0,0)]),('tolbi_pot_tall','map_119',35,10,1,1,[(0,0)]),('tolbi_stone','map_119',2,23,1,1,[(0,0)]),('tolbi_boulder','map_119',4,23,1,1,[(0,0)]),('tolbi_stump','map_119',37,30,1,1,[(0,0)]),('kalay_blossom','map_093',21,19,1,1,[(0,0)]),('bilibin_shrub','map_031',0,27,1,1,[(0,0)]),('kalay_well','map_093',28,16,2,2,[(0,0),(1,0),(0,1),(1,1)]),('complete_palm','map_119',12,7,3,4,[(1,3)])]
# Import approved foliage and a complete fenced bed as whole, inspected objects.
ald=mapfab.Source.get('alderwatch/exterior')
# Garden's foreground layer 2 includes neighboring tree art; only native layer 1 constitutes the complete bed.
foot=[(x,y) for y in range(7) for x in range(7) if ald.cell(0,21+x,27+y)[1]==255 and not ald.transparent(1,ald.cell(1,21+x,27+y)[0]&4095)]
foot.append((4,0))  # complete the fence gap where the original garden had a tree
D.extend([('alder_planting_bed','alderwatch/exterior',21,27,7,7,foot),('alder_blue_tree','alderwatch/exterior',5,28,5,5,[(x,y) for y in range(5) for x in range(5) if not ald.transparent(1,ald.cell(1,5+x,28+y)[0]&4095)]),('alder_herbs','alderwatch/exterior',4,7,1,1,[(0,0)]),('alder_hedge','alderwatch/exterior',3,7,1,1,[(0,0)])])
props={};lib=(BASE/'capital.tsv').read_text()+'\nprefab\taf_clean_fence\talderwatch/exterior\t22\t27\t1\t1\tprop\t\t0\n';sheet=Image.new('RGB',(700,450),'#28373a');draw=ImageDraw.Draw(sheet)
for i,(name,ref,x,y,w,h,foot) in enumerate(D):
 src=mapfab.Source.get(ref); layers=[1] if name.startswith('alder_') else [1,2]; art={(dx,dy) for dx in range(w) for dy in range(h) if any(not src.transparent(l,src.cell(l,x+dx,y+dy)[0]&4095) for l in layers)};assert art>=set(foot),(name,art)
 # Preserve every art cell, including canopy portions that do not block the party.
 props[name]=dict(name=name,source=ref,origin=(x,y),cells=foot,overhead=sorted(art-set(foot)),w=w,h=h,uses=1,layers=layers)
 lib+=f'\nprefab\taf_{name}\t{ref}\t{x}\t{y}\t{w}\t{h}\tprop\t\t0\n'
 # Render actual isolated upper layer source art on the destination grass through Map Factory.
 mini=dict(id='af_prop_review',label='AFPropReview',size=[max(w,2),max(h,2)],library=str(P/'capital.tsv'),tileset='map_119',composite=True,sections=[dict(name='prop',ops=[dict(op='fill',terrain='grass'),dict(op='overlay',prefab='af_'+name,at=[0,0],layers=layers,floor_only=False)])]);(P/'capital.tsv').write_text(lib)
 bb=mapfab.Builder(mini);bb.build();im=mapfab.render(bb).resize((max(w,2)*16,max(h,2)*16));xx=(i%5)*140;yy=(i//5)*150;sheet.paste(im,(xx,yy+18));draw.text((xx+2,yy+3),name,fill='white')
sheet.save(P/'curated-props.png')
# Retain 21 existing complete palms and existing perimeter, all doors. Furnish additional garden and service pockets.
base=mapfab.Builder(s);base.build();seen,_=sim.reach(mapfab.FabMap(base),[(5,36)]);assert assetforge._connected(seen)
# Keep paths and gates, all original foreground art (including tree canopy), all NPC approach cells, and complete building rectangles reserved.
reserved=set();paving=set();ground_names={'civic_grass','civic_grass2'}
for op in s['sections'][0]['ops']:
 if op['op']=='overlay' and op.get('prefab','').startswith('civic_') and op['prefab'] not in ground_names: paving.add(tuple(op['at']))
 if op['op']=='place' or op.get('prefab')=='full_palm':
  x,y=op['at'];w,h=base.lib.prefabs[op['prefab']]['rect'][2:];reserved.update((a,b) for a in range(x,x+w) for b in range(y,y+h))
for n in s['entrances']+s['npcs']:
 reserved.update((n['x']+a,n['y']+b) for a in range(-1,2) for b in range(-1,2))
for x,y in seen:
 k=y*W+x;p,b,z=base.m.layers[0][k]
 if b!=0 or base.tables.shapes[z]!=(0,0,0,0) or any(base.m.layers[l][k][0]!=base.fill[l][0] for l in (1,2)):reserved.add((x,y))
# User rejected empty lawns and even spacing: localized functional garden and supply clusters, not whole-map random scatter.
# Each zone selects its own pool and keeps the full connected walk mask. Reserve paths but allow ring of free grass.
zones=[('royal_planting_bed',(17,1,11,10),['alder_planting_bed'],1),('south_east_shade_grove',(29,20,10,9),['complete_palm'],2),('east_shade_grove',(42,20,9,9),['complete_palm'],2),('residential_well',(16,20,9,9),['kalay_well'],1),('north_civic_grove',(12,1,22,10),['complete_palm','bilibin_shrub','kalay_blossom','tolbi_boulder','alder_herbs','alder_hedge'],5),('north_east_garden',(29,1,20,10),['complete_palm','bilibin_shrub','kalay_blossom'],4),('west_market_verge',(1,15,12,11),['tolbi_urn','tolbi_pot_gold','tolbi_pot_tall','bilibin_shrub'],4),('south_civic_garden',(17,19,20,9),['kalay_well','kalay_blossom','bilibin_shrub','tolbi_boulder','alder_hedge','alder_herbs'],5),('east_residential_garden',(36,17,15,11),['complete_palm','bilibin_shrub','kalay_blossom','tolbi_stone'],5),('southern_house_yards',(16,28,33,9),['tolbi_urn','tolbi_pot_gold','kalay_blossom','bilibin_shrub','tolbi_stone'],6),('west_gate_garden',(1,26,17,11),['bilibin_shrub','kalay_blossom','tolbi_stone'],4)]
# Map Factory mixed builder lets Assetforge actually stamp different native donor art into a map-local palette. Run furnish before finalization.
s2=copy.deepcopy(s);s2['library']=str(P/'capital.tsv');s2['composite']=True;s2['note']='Detached Assetforge-furnished district study. World gate remains unrouted; no production installation.'
all_placed=[];floor=set(seen);taken=set();oldops=s2['sections'][0]['ops'];outops=[]
class FurnishingBuilder(mapfab.Builder):
 def op_exit(self,sec,rect,i,op,rng):
  super().op_exit(sec,rect,i,op,rng)
  global floor
  for j,(zone,(x,y,w,h),pool,n) in enumerate(zones):
   # Keep the one-cell ring within each district. The full floor, not the district alone, is used for connectivity checks.
   outside={(a,b) for a,b in floor if not (x<=a<x+w and y<=b<y+h)}
   candidates=[props[k] for k in pool];before=list(self.m.layers[0]);before_upper=[list(a) for a in self.m.layers]
   r=reserved|taken|outside|paving
   if zone in ('royal_planting_bed','south_east_shade_grove','east_shade_grove'):
    prop=candidates[0];r0=taken|outside
    valid=[(xx,yy) for xx,yy in assetforge.sites(prop,floor,r0) if not ({(xx+dx,yy+dy) for dx,dy in prop['cells']+prop['overhead']}&(paving|reserved|taken))]
    print('large valid',zone,valid,flush=True)
    if valid:
     xx,yy=valid[0];need={(xx+dx+a,yy+dy+bb) for dx,dy in prop['cells'] for a in (-1,0,1) for bb in (-1,0,1)}|{(xx+dx,yy+dy) for dx,dy in prop['overhead']}
     # Reserve the rest of the map; the real tool still validates ring and connected floor.
     r=r0|(floor-need)
   placed,floor=assetforge.furnish(self,candidates,floor,count=n,seed=266+j,reserved=r,owner=('assetforge',j,zone))
   for q in placed:
    prop=next(p for p in candidates if p['source']==q['source'] and p['origin']==tuple(q['origin']));xx,yy=q['at'];
    # Normalize lower layer to recipient grass and flat solid collision. Assetforge copies source elevation; this is an explicit safe adapter for outdoor props.
    for dx,dy in prop['cells']:
     k=(yy+dy)*W+xx+dx;self.m.layers[0][k]=(before[k][0],255,self.tables.shape((0,0,0,0)))
    for dx,dy in prop['cells']+prop['overhead']:
     for l in (1,2):
      if l not in prop['layers']:self.m.layers[l][(yy+dy)*W+xx+dx]=before_upper[l][(yy+dy)*W+xx+dx]
     taken.update((xx+dx+a,yy+dy+b) for a in range(-1,2) for b in range(-1,2))
    all_placed.append(dict(q,name=prop['name'],zone=zone,blocked=prop['cells'],overhead=prop['overhead']))
    outops.append(dict(op='overlay',prefab='af_'+prop['name'],at=list(q['at']),layers=prop['layers'],floor_only=False))
    for dx,dy in prop['cells']:outops.append(dict(op='stash',at=[xx+dx,yy+dy],cells=[[[255,0]]]))
    if prop['name']=='alder_planting_bed':
     # Replace the donor's one stray tree tile with an intact matching rail, on the real map factory layer.
     fix=dict(op='overlay',prefab='af_clean_fence',at=[xx+4,yy],layers=[1],floor_only=False)
     self.op_overlay(sec,rect,i,fix,rng);outops.append(fix)
    if prop['name']=='kalay_well':
     # Give the well a complete civic-paving apron without changing its collision.
     for gy in range(yy-1,yy+3):
      for gx in range(xx-1,xx+3):
       if (gx,gy) not in seen or (gx,gy) in reserved:continue
       fix=dict(op='overlay',prefab='civic_p',at=[gx,gy],layers=[0],floor_only=False)
       self.op_overlay(sec,rect,i,fix,rng);outops.append(fix)
   print(zone,len(placed),'of',n,flush=True)
b=FurnishingBuilder(s2);b.build();print('assetforge placements',len(all_placed),flush=True);mapfab.render(b,path=P/'assetforge-direct.png')
# Publish ordinary Map Factory recipe, with selection and runtime stamping done by actual Assetforge above.
# Verify the normalized asset art/collision against the same source with standard Map Factory, not a bespoke grid generator.
s2['sections'][0]['ops']=oldops+outops;s2['note']+=' Assetforge selections exported as transparent overlays and flat solid footprints.'
(P/'candidate.json').write_text(json.dumps(s2,indent=2)+'\n');c=mapfab.Builder(s2);c.build();mapfab.render(c,path=P/'candidate.png');fm=mapfab.FabMap(c)
reach,_=sim.reach(fm,[(5,36)]);edge={(x,y) for x in range(W) for y in range(H) if x in (0,W-1) or y in (0,H-1)}
assert reach&edge=={(5,37),(6,37)};assert all((e['x'],e['y']) in reach for e in s2['entrances']);assert all(any((n['x']+dx,n['y']+dy) in reach for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]) for n in s2['npcs']);assert all(c.m.layers[0][(q['at'][1]+dy)*W+q['at'][0]+dx][1]==255 for q in all_placed for dx,dy in q['blocked'])
# Compare actual Assetforge and Map Factory visual output and all collision/height records; exact pixel equality for final accepted art.
from PIL import ImageChops
same=ImageChops.difference(Image.open(P/'assetforge-direct.png'),Image.open(P/'candidate.png')).getbbox() is None
# Shape indices can differ across distinct compilation orders, compare resolved shape records.
assert all((a[1],b.tables.shapes[a[2]])==(v[1],c.tables.shapes[v[2]]) for a,v in zip(b.m.layers[0],c.m.layers[0]))
f,_=ashcol.audit(fm);core.overlay(fm,.28,1,False,None,{(a['gx'],a['gz']):(255,140,0) for a in f}).save(P/'collision.png');(P/'ashcol.json').write_text(json.dumps(f,indent=2));rep=dict(status='DETACHED STATIC — no native installation',placements=len(all_placed),by_type=dict(collections.Counter(q['name'] for q in all_placed)),by_zone=dict(collections.Counter(q['zone'] for q in all_placed)),actual_assetforge_and_recipe_pixel_identical=same,ground_collision_identical=True,static_ashcol_candidates=len(f),reachability=mapfab.reachability(c),composition=mapfab.composition(c),composite_budget=mapfab.composite_budget(c),all_door_returns_and_npc_approaches_reachable=True,edge_reachable=sorted(reach&edge),placement_records=all_placed,limitations=['No native build or world route, composite palette and animation require native review.','This is a furnishing trial, not architectural acceptance.'])
(P/'report.json').write_text(json.dumps(rep,indent=2));print(json.dumps(rep,indent=2),flush=True)
