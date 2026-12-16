import sys,json,copy
from pathlib import Path
from PIL import Image,ImageChops
sys.path[:0]=['tools/ashfall_devkit','tools/ashfall_devkit/map_factory','tools/qa/collision']
import mapfab as mf,forge_qa as qa,visualforge as vf,ashcol,core,environmentforge as ef
E=Path('docs/round309-evidence'); O=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/r309-images'); T=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/tmp/r309'); O.mkdir(parents=True,exist_ok=True)
def save(name,obj): (E/(name+'.json')).write_text(json.dumps(obj,indent=2,default=list)+'\n')
for i in (1,2):
 s=json.loads((T/'dungeon'/f'df_furnished_review_f{i}.json').read_text()); b=mf.Builder(s);b.build();base=copy.deepcopy(s);base['sections'][0]['ops']=[o for o in base['sections'][0]['ops'] if o['op']!='furnish_outdoor'];a=mf.Builder(base);a.build()
 before=mf.render(a);after=mf.render(b);before.save(O/f'Floor-{i}-Before.png');after.save(O/f'Floor-{i}.png')
 diff,mask=vf.measure(before,after); allowed=set((x+dx,y+dy) for r in b.outdoor_furnishing for x,y in [r['at']] for li,dx,dy in r['art']); outside=sum(1 for y in range(mask.height) for x in range(mask.width) if mask.getpixel((x,y)) and (x//16,y//16) not in allowed)
 assert outside==0 and diff['changed_pixels']>0
 layers1=mf.layer_pixels(a);layers2=mf.layer_pixels(b);assert layers1[0].tobytes()==layers2[0].tobytes()
 save(f'Floor-{i}-Visual-Review',dict(status='passed',diff=diff,unplanned_changed_pixels=outside,ground_pixels_preserved=True,placements=b.outdoor_furnishing))
 vis,frames=ef.furnishing_visibility(a,b,[0,1,16,28,52]);save(f'Floor-{i}-Blend-Review',vis)
 for t,frame in zip([0,1,16,28,52],frames):frame.save(O/f'Floor-{i}-Tick-{t}.png')
 fm=mf.FabMap(b); findings,missing=ashcol.audit(fm,[]); probes,unplanned=ashcol.approach_plan(fm,findings,True);core.overlay(fm,scale=1).save(O/f'Floor-{i}-Collision.png');save(f'Floor-{i}-Ashcol',dict(status='unverified',findings=findings,missing=missing,probes=probes,unplanned=unplanned))
 out=T/f'floor{i}-disk';mf.write_output(s,b,out,prov_root=T/'provenance');disk,_=mf.check(s,out);save(f'Floor-{i}-Disk-Review',disk);q=qa.qa_spec(s);save(f'Floor-{i}-Forge-QA',q)
 print(i,diff,'outside',outside,'ashcol',len(findings),len(probes),len(unplanned),'disk',disk['status'],disk['budget']['status'],'forgeqa',q['status'],'architecture',q['checks']['dungeon_architecture']['status'],flush=True)
