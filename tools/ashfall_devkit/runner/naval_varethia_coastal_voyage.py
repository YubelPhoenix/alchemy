#!/usr/bin/env python3
"""Native diagnostic voyage from registered west berth to refitted east beach.
The route is precomputed on the existing hull mask, then played with keys.
Non-registered beaches are deliberately not authorized landing sites.
"""
import argparse,json
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp
OP={'LEFT':'RIGHT','RIGHT':'LEFT','UP':'DOWN','DOWN':'UP'}
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('rom','elf','base-save','out','route'):p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();assert not a.out.exists();route=json.loads(a.route.read_text());legs=route['legs'];land=(7912,3928);water=(7888,3928);assert tuple(route['start'])==water
 flags=['0x161','0x111','0x845','0x847','0x89e','0x96f','0x89f','0x8e2','0x9a7','0x9ba','0xb13','0xb14','0xb15']
 r=Run({'name':'Pass457 Varethia refitted coast native voyage and return','start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':105,'xz':list(land),'flags':flags}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
 r.rep['status']='running';r.rep['observations']=[];r.rep['route']=route;r.write_report();r.s=None
 def state(name,xy,mode,shot=False):
  st=r.snap([0xb13,0xb14,0xb15]);st['mode']=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0];st['label']=name;r.rep['observations'].append(st)
  if shot:r.s.shot(a.out/(name+'.png'))
  r.write_report();assert (st['x'],st['z'])==tuple(xy) and st['mode']==mode and st['scene']==r.scene_id('SceneId_WorldMap'),st;return st
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);state('01-west-land',land,0,True);r.s.press('A',.8);state('02-board',water,3,True)
  for i,(key,n,end) in enumerate(legs):
   r.s.hold([key],n);r.s.run(1);state(f'out-{i:02d}',end,3,i in (14,28,47,56,70,85))
  end=route['target'];state('03-east-beach-from-ship',end,3,True);r.s.press('A',.5);state('04-unregistered-landing-denied',end,3,True)
  r.step(90,{'native_save':{'flags':['0xb13','0xb14','0xb15']}});b=sp.Sav(r.saved.read_bytes()).buffer(0);assert (sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536,b[sp.SAVEBLOCK_OFF+0x1f2])==(*end,3)
  r.step(91,{'reload':True});r.s.run(60);state('05-east-continue',end,3,True)
  for i in reversed(range(len(legs))):
   key,n,_=legs[i];r.s.hold([OP[key]],n);r.s.run(1);state(f'return-{i:02d}',legs[i-1][2] if i else water,3,i in (56,28,0))
  r.s.press('A',.8);state('06-return-land',land,0,True);assert r.flag(0xb14) and r.flag(0xb15)
  r.rep['ok']=True;r.rep['status']='passed'
 except Exception as e:
  r.rep['ok']=False;r.rep['status']='failed';r.rep['error']=repr(e);print(repr(e),flush=True)
  if r.s:r.s.shot(a.out/'failure.png')
 finally:
  r.write_report()
  if r.s:r.s.stop()
 return int(not r.rep['ok'])
if __name__=='__main__':raise SystemExit(main())
