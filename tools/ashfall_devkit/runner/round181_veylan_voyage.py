#!/usr/bin/env python3
"""Diagnostic Port Veylan start; earn dispatch, sail to mainland without patching state.
The original registered berth route is reused exactly, including its nonstraight return.
"""
import argparse,json
from pathlib import Path
from ashfall_runner import Run

PORT='SceneId_NorthroadPortVeylan'; WORLD='SceneId_WorldMap'; TOWN='SceneId_Lalivero'
FLAGS=[0xb13,0xb14,0xb15,0xb46,0xb8b,0xb47,0xb8c]

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('rom','elf','base-save','out'): p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args(); assert not a.out.exists()
 sc={'name':'round181-veylan-actual-dispatch-voyage','start':{'mode':'diagnostic','scene':PORT,'entrance':1,'xz':[200,284],'flags':['0x161','0x111','0x845','0x847','0x89e','0x96f','0x89f','0x8e2','0x950','0x9b8','0xb13','0xb14','0xb15','0xb18','0xb46'],'clear':['0xb8b','0xb47','0xb8c','0x9a7','0x9ba','0xb40'],'coins':100}}
 r=Run(sc,a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless');r.s=None
 rep=r.rep;rep.update(status='running',observations=[],sailing=[])
 idx=0
 def step(st):
  nonlocal idx
  r.step(idx,st);idx+=1;r.write_report()
 def state(label,scene,flagset,mode=None,xy=None):
  st=r.snap(FLAGS);st['mode']=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0];st['label']=label
  rep['observations'].append(st);r.write_report();r.s.shot(a.out/(label+'.png'))
  assert st['scene']==r.scene_id(scene),st
  assert all(r.flag(k)==v for k,v in flagset.items()),st
  if mode is not None:assert st['mode']==mode,st
  if xy:assert max(abs(st[k]-v) for k,v in zip(('x','z'),xy))<=3,st
  return st
 def walk(pt,scene=PORT,tol=5):step({'walk_to':list(pt),'tol':tol,'budget':80,'expect_scene':scene})
 def talk(actor,shot=None):
  step({'press':'UP','hold':0.08,'wait':0.4});step({'press':'A','wait':1.0});step({'expect':{'dialogue':'open','talk_actor':actor}})
  if shot:step({'shot':shot})
  step({'free':True,'max':40,'shots':True,'reject_menu':True})
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
  state('01-start',PORT,{0xb8b:0,0xb47:0,0xb8c:0,0xb15:1})
  talk(8,'02-dispatch-offer');state('03-accepted',PORT,{0xb8b:1,0xb47:0,0xb8c:0})
  walk((200,344));walk((280,344))
  for pt in [(336,344),(376,344),(392,360),(456,360),(456,232),(488,232),(488,216),(520,216),(520,136),(536,136),(536,120)]:walk(pt,tol=3 if pt==(536,120) else 5)
  step({'press':'UP','hold':0.06,'wait':0.2});step({'press':'A','hold':0.12,'wait':1.5});step({'expect':{'dialogue':'open','talk_actor':11}});step({'press':'A','hold':0.12,'wait':3})
  state('04-eastern-mooring',WORLD,{0xb8b:1,0xb47:0,0xb15:1},0,(7912,3928))
  step({'press':'A','hold':0.12,'wait':1.5});state('05-east-boarded',WORLD,{0xb8b:1,0xb47:0,0xb15:1},3,(7888,3928))
  legs=json.loads(Path(__file__).with_name('naval_ship_chart_return.json').read_text())
  for leg in legs:
   r.s.hold([leg['key']],leg['frames']);r.s.run(1);st=r.snap(FLAGS);rep['sailing'].append({'expected':leg['end'],'actual':[st['x'],st['z']]});r.write_report();assert [st['x'],st['z']]==leg['end'],(leg,st)
  state('06-mainland-water',WORLD,{0xb8b:1,0xb47:0,0xb15:1},3,(6216,3000))
  step({'press':'A','wait':1.5});state('07-mainland-landed',WORLD,{0xb8b:1,0xb47:0,0xb15:0},0,(6192,3000))
  step({'native_save':{'flags':[hex(f) for f in FLAGS]}});step({'reload':{'flags':{'0xb8b':1,'0xb47':0,'0xb8c':0,'0xb15':0}}});state('08-mainland-continue',WORLD,{0xb8b:1,0xb47:0,0xb15:0},0,(6192,3000))
  rep.update(ok=True,status='passed')
 except Exception as e:
  rep.update(ok=False,status='failed',error=repr(e));print(repr(e),flush=True)
  if r.s:
   try:r.s.shot(a.out/'failure.png')
   except Exception:pass
 finally:
  r.write_report()
  if r.s:r.s.stop()
 print(rep.get('ok'),flush=True);return int(not rep.get('ok'))
if __name__=='__main__':raise SystemExit(main())
