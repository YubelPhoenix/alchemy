"""Detached benchmark, exercising actual Townforge/Map Factory/Assetforge APIs."""
import json,sys
from pathlib import Path
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import townforge as t,mapfab as m,assetforge as a,forge_qa as q,sim
D=Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True)
def write(name,obj): (D/(name+'.json')).write_text(json.dumps(obj,indent=2,default=list)+'\n')
s=dict(id='sdk_settlement_benchmark',label='SdkSettlementBenchmark',size=[34,30],seed=292,library='docs/round292-evidence/benchmark.tsv',layout='organic',ground='grass',paving='cobble',districts=[dict(name='homes',kind='residential',count=3,buildings=['tolbi_house','tolbi_cottage','tolbi_dome']),dict(name='market',kind='commercial',count=2,buildings=['tolbi_shop','tolbi_inn'])],spaces=[dict(district='homes',kind='garden',size=[9,9],feature='af_alder_planting_bed'),dict(district='market',kind='courtyard',size=[6,6],feature='af_kalay_well',solid_cells=[[0,0],[1,0],[0,1],[1,1]])],vegetation=0,npcs=2,terrain_review={'strict':True,'reviewed':{}})
lib=m.Library(s['library'],mixed=True)
reviews={name:lib.terrain_review(name) for name in ('grass','cobble','water')}
s['terrain_review']['reviewed']={name:r['sha256'] for name,r in reviews.items()}
write('Terrain-Reviews',reviews);write('Town-Input',s)
# Actual curated native palm + boulder, already reviewed in R275; re-review current source.
props=[dict(name='complete_tolbi_palm',source='map_119',origin=[12,7],w=3,h=4,cells=[[1,3]],overhead=[[0,1],[0,2],[1,0],[1,1],[1,2],[2,1],[2,2]]),dict(name='tolbi_boulder',source='map_119',origin=[4,23],w=1,h=1,cells=[[0,0]],overhead=[])]
pr=[]
for prop in props:
 r=a.outdoor_review(prop);prop['reviewed_outdoor']={k:r[k] for k in ('sha256','edge_contacts')};pr.append(r)
write('Donor-Reviews',pr)
# Reserve two complete palm lots during Townforge's initial layout, rather than
# trying to squeeze the artwork into incidental leftover space after planning.
s['size']=[36,32]
s['landscaping']=[dict(district='homes',size=[5,6],props=[props[0]]),dict(district='market',size=[5,6],props=[props[0]]),dict(district='market',size=[3,3],props=[props[1]])]
write('Town-Input',s)
p=t.Plan(s).build();e=p.exterior_spec();print('planned',p.doors,p.npcs,[(l['district'],l['rect']) for l in p.landscape_lots],flush=True)
# Test an interior-density threshold separately from the outer safety barrier.
e['settlement_review']['min_interior_occupied_share']=0.20
# Close the flat diagnostic perimeter using the reviewed native water donor.
e['sections'].insert(-1,dict(name='perimeter',ops=[dict(op='boundary',terrain='water',reviewed_sha256=reviews['water']['sha256'])]))
write('Benchmark-Spec',e)
c=m.Builder(e);c.build();m.render(c,path=D/'Benchmark.png');write('Placements',c.outdoor_furnishing)
print('after',m.reachability(c),m.settlement_composition(c),flush=True)
qa=q.qa_spec(e);write('Forge-QA',qa);print('QA',qa['status'],{k:v['status'] for k,v in qa['checks'].items()},flush=True)
