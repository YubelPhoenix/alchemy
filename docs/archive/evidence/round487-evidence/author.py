import sys, pathlib,json,copy
from collections import Counter
R=pathlib.Path.cwd(); O=R.parent/'round487'; sys.path.insert(0,str(R/'tools/ashfall_devkit/map_factory'))
import mapfab as mf, townforge as tf, assetforge as af, sim
# First capital detached redesign: native Tolbi kit and contiguous 32px tier.
lib=O/'capital-native.tsv'; lib.write_text((R/'tools/ashfall_devkit/map_factory/prefabs/stucco.tsv').read_text()+ '\nprefab\tcliff\tmap_119\t9\t1\t2\t2\tcliff,terrace\t\t0\n'+'prefab\tstairs\tmap_119\t3\t7\t2\t4\tstairs,terrace\t\t0\n'+'terrain\tr487_bank\tmap_119\t9\t2\t2\t1\twall\t\t0\n')
for src,x,y,w,h in [('map_119',9,1,2,2),('map_119',3,7,2,4)]:
 (O/f'donor-{x}-{y}.json').write_text(json.dumps(af.donor_review(dict(source=src,origin=[x,y],w=w,h=h,cells=[],overhead=[])),indent=2))
base=dict(id='caer_vareth_r487',label='CaerVarethR487',library=str(lib),size=[52,44],seed=487,layout='organic_terrace',ground='grass',paving='cobble',districts=[dict(name='upper_court',kind='residential',tier='upper',count=5,buildings=['tolbi_dome','tolbi_house','tolbi_house_b','tolbi_cottage'],min_distinct_buildings=4),dict(name='lower_market',kind='commercial',tier='lower',count=4,buildings=['tolbi_shop','tolbi_inn','tolbi_cottage','tolbi_dome'],min_distinct_buildings=4)],terrace=dict(height=4,edge_y=22,columns=[12,25,40],treads=[0,1]),vegetation=0,npcs=6,avoid_adjacent_repeats=True)
# Preserve fountain as the upper civic landmark; explicitly reserve its solid footprint and walking ring.
l=mf.Library(str(lib)); fountain=[list((x,y)) for x,y,li,c in l.prefab_cells('fountain')[1] if li==0 and c[1] not in (0,255)]
base['spaces']=[dict(district='upper_court',kind='courtyard',size=[8,8],feature='fountain',solid_cells=fountain)]
(O/'capital-input.json').write_text(json.dumps(base,indent=2)+'\n')
plan=tf.Plan(base).build();s=plan.exterior_spec();print('doors',plan.doors,flush=True)
# Author a detached closed perimeter; no public entrance authorized in the installed map.
# Map Factory boundary operates on flat perimeters; upper edge may already be shaped by terrace.
# Use a final explicit visible boundary with matching collision on ordinary edge cells,
# preserving the single declared candidate route. Actual town stays untouched.
b=mf.Builder(s);b.build(); w,h=b.m.W,b.m.H; exitc=tuple(s['settlement_review']['edge_exits'][0]['cell']); rng=b.rng({'name':'enclosure'},0)
for y in range(h):
 for x in range(w):
  if x not in (0,w-1) and y not in (0,h-1): continue
  if (x,y)==exitc:continue
  # existing native terrain reviewed; retain old shape at raised rim for collision.
  src,c=b.terrain_at('r487_bank',x,y,rng);cell=b.tables.adopt(src,c,0); _,_,z=b.m.layers[0][y*w+x]
  b.m.put(0,x,y,(cell[0],255,z)); b.m.solid[y*w+x]=True
b.tables.finalize(b.m.layers)
rep=mf.reachability(b);fm=mf.FabMap(b); start=(s['entrances'][0]['x'],s['entrances'][0]['y']); seen,_=sim.reach(fm,[start],strict=True)
heights=Counter(fm.cell(x,y)['shape_def'][1]*8 for x,y in seen if fm.cell(x,y)['shape_def'][0]&15==0)
print('reachability',rep,'heights',heights,flush=True)
(O/'capital-spec.json').write_text(json.dumps(s,indent=2)+'\n'); (O/'capital-report.json').write_text(json.dumps(dict(reach=rep,heights=heights,doors=plan.doors,actors=plan.npcs,spaces=plan.public_spaces,composition=mf.composition(b),perimeter_exit=exitc),indent=2)+'\n')
mf.render(b,path=O/'capital-candidate.png');
