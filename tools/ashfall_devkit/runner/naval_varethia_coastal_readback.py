#!/usr/bin/env python3
"""Read-only collision and ordinary-input walking across the refitted beaches.
Each boot uses a diagnostic field fixture, not natural landfall.
"""
import argparse,json,hashlib
from pathlib import Path
from ashfall_runner import Run
from naval_readback import loaded_collision
from naval_extended_world import ExtendedTerrain,ROOT,TABLE
import save_patch as sp
FIXTURES={'east':(9490,4650,'LEFT',-1,0,180),'south':(8410,5147,'UP',0,-1,96),'north':(9079,3473,'LEFT',-1,0,80)}
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key in ('rom','elf','base-save','out','terrain-report'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--beach',choices=FIXTURES,required=True);a=p.parse_args();assert not a.out.exists()
 report=json.loads(a.terrain_report.read_text());assert hashlib.sha256((ROOT/TABLE).read_bytes()).hexdigest()==report['candidate_sha256']
 t=ExtendedTerrain(block_rows=656);x,z,key,dx,dz,frames=FIXTURES[a.beach]
 r=Run({'name':'Pass457 Varethia refitted '+a.beach+' beach native walk','start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':105,'xz':[x,z],'flags':['0x161','0x111','0x845','0x847','0x89e','0x96f','0x89f','0x8e2','0x9a7','0x9ba'],'clear':['0xb13','0xb14','0xb15']}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
 r.rep['status']='running';r.rep['observations']=[];r.rep['terrain_sha256']=report['candidate_sha256'];r.write_report();r.s=None
 def observe(name):
  m=r.snap();r.s.shot(a.out/(name+'.png'));assert m['scene']==r.scene_id('SceneId_WorldMap'),m
  cx,cz=int(m['x']),int(m['z']);lo=r.g.read(0x06004000,4096);up=r.g.read(0x06005000,4096);shapes=r.g.read(0x0202c000,4096);errors=[];n=0
  for b in range(cz//4*4-64,cz//4*4+64,4):
   for c in range(cx//4*4-64,cx//4*4+64,4):
    want=t.collision(c,b);actual=loaded_collision(lo,up,shapes,c,b);n+=1
    if want!=actual:errors.append([c,b,want,actual])
  code=t.collision(cx,cz);m.update(label=name,terrain_code=code,collision_samples=n,mismatches=errors);r.rep['observations'].append(m);r.write_report();assert not errors,errors[:8];return m
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);m=observe('01-beach');assert (m['x'],m['z'])==(x,z) and m['terrain_code']==5,m
  # Continuous controller walking in short increments; stop on first grass tile.
  for i in range(frames//8):
   r.s.hold([key],8);r.s.run(1);m=r.snap();code=t.collision(int(m['x']),int(m['z']))
   if code==7:break
  m=observe('02-inland-grass');assert m['terrain_code']==7 and (m['x']-x)*dx+(m['z']-z)*dz>16,m
  r.step(90,{'native_save':{'flags':[]}});b=sp.Sav(r.saved.read_bytes()).buffer(0);assert (sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536)==(m['x'],m['z'])
  r.step(91,{'reload':True});r.s.run(60);p=observe('03-native-continue');assert (p['x'],p['z'])==(m['x'],m['z']) and p['terrain_code']==7,p
  r.rep['ok']=True;r.rep['status']='passed'
 except Exception as e:
  r.rep['ok']=False;r.rep['status']='failed';r.rep['error']=repr(e);print(repr(e),flush=True)
 finally:
  r.write_report()
  if r.s:r.s.stop()
 return int(not r.rep['ok'])
if __name__=='__main__':raise SystemExit(main())
