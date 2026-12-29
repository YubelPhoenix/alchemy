"""Detached integration benchmark. No source registration or gameplay modification."""
import json,sys
from pathlib import Path
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m,townforge as t,forge_qa as q
D=Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True)
def write(name,obj): (D/(name+'.json')).write_text(json.dumps(obj,indent=2,default=list)+'\n')
s=json.loads(Path('docs/round292-evidence/Town-Input.json').read_text())
s['library']='docs/round293-evidence/benchmark.tsv';s['clustered']=True
lib=m.Library(s['library'],mixed=True)
reviews={name:lib.terrain_review(name) for name in ('grass','cobble','water','shore_w')}
s['terrain_review']['reviewed']={name:r['sha256'] for name,r in reviews.items()}
s['districts'][0]['count']=4;s['districts'][1]['count']=3
s['districts'][0]['buildings'].append('tolbi_house_b')
s['size']=[36,32];s['connected_blocks']=True
s['districts'][0]['min_distinct_buildings']=4;s['districts'][1]['min_distinct_buildings']=2
write('Town-Input',s);write('Terrain-Reviews',reviews)
p,attempts=t.plan_candidates(s,list(range(292,301)));write('Seed-Attempts',attempts);e=p.exterior_spec();e['settlement_review']['min_interior_occupied_share']=0.20
W,H=s['size'];e['sections'].insert(-1,dict(name='perimeter',ops=[dict(op='boundary',terrain='water',reviewed_sha256=reviews['water']['sha256']),dict(op='shoreline',water='water',rect=[W-1,1,1,H-2],variants={'W':dict(terrain='shore_w',sha256=reviews['shore_w']['sha256'])})]))
write('Benchmark-Spec',e)
b=m.Builder(e);b.build();m.render(b,path=D/'Benchmark.png');write('Placements',b.outdoor_furnishing)
print('settlement',m.reachability(b),m.settlement_composition(b),flush=True)
qa=q.qa_spec(e);write('Forge-QA',qa);print('QA',qa['status'],{k:v['status'] for k,v in qa['checks'].items()},flush=True)
