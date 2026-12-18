"""Round 304 detached source-backed terrain study. No game source writes."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
sys.path.insert(0,'tools/ashfall_devkit')
import mapfab as mf
import visualforge as vf
import forge_qa as qa
from PIL import Image

out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
def write(name,obj): (out/name).write_text(json.dumps(obj,indent=2,default=list)+'\n')
s=json.loads(Path('docs/round296-evidence/Landscape-Spec.json').read_text())
a=mf.Builder(s);a.build();a.comp.anim_script();print('base',a.comp.report(),flush=True)
mf.render(a,path=out/'Before.png')
# Distinct, visually reviewed ground-only metatiles from the unobstructed eastern grass verge.
# Retain the old library; the candidate uses a separate detached library.
libpath=Path('docs/round304-evidence/texture-study.tsv')
lines=Path(s['library']).read_text().splitlines();i=next(i for i,l in enumerate(lines) if l.startswith('terrain\tgrass\t'))
lines[i:i+1]=[f'texture\tgrass\talderwatch/exterior\t{x}\t{y}\t1\t1\taligned' for x,y in [(30,8),(32,8),(33,9)]]
libpath.write_text('\n'.join(lines)+'\n')
s['library']=str(libpath);lib=mf.Library(s['library'],mixed=True);review=lib.terrain_review('grass');write('Terrain-Review.json',review)
print('flags',review['flags'],flush=True)
s['terrain_review']['reviewed']['grass']=review['sha256']
s['resource_budget']=dict(max_palette_rows=14,max_tiles=1024,max_channel_error=0)
write('Texture-Spec.json',s)
try:
 b=mf.Builder(s);b.build(); b.comp.anim_script();print('candidate',b.comp.report(),flush=True)
except mf.FabError as e:
 write('Result.json',dict(status='failed',reason=str(e),baseline=a.comp.report()));print('rejected',e,flush=True);sys.exit(1)
# Preserve actual placements, ground behaviour and shapes, not table indices.
assert a.outdoor_furnishing==b.outdoor_furnishing
assert a.m.placements==b.m.placements
for old,new in zip(a.m.layers[0],b.m.layers[0]):
 assert old[1]==new[1] and a.tables.shapes[old[2]]==b.tables.shapes[new[2]]
assert a.m.owner==b.m.owner and a.m.reserved==b.m.reserved
for layer in (1,2):
 def im(obj):return mf.project().render_detailed(obj.primary.row,selected=layer,scene_data=mf.scene_data(obj))[0]
 assert im(a).tobytes()==im(b).tobytes()
mf.render(b,path=out/'After.png')
print('preservation passed',flush=True)
write('Result.json',dict(status='static diagnostic',baseline=a.comp.report(),candidate=b.comp.report(),resource_budget=b.resource_budget,reachability=mf.reachability(b),ground_behavior_and_shape_preserved=len(a.m.layers[0]),upper_layer_pixels_identical=True,placements_preserved=len(b.outdoor_furnishing)))
# Independent Forge QA, not approval.
r=qa.qa_spec(s);write('Forge-QA.json',r); print('Forge QA',r['status'],flush=True)
