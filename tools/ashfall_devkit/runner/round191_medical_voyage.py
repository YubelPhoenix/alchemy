#!/usr/bin/env python3
"""Earn a medical cargo in Lalivero and sail it to Veylan using native keys.
Diagnostic prior-dispatch fixture with encounters disabled to isolate transport.
No writes to live state; the cargo, return reward and delivery are earned.
"""
import argparse,json
from pathlib import Path
from ashfall_runner import Run
TOWN='SceneId_Lalivero';WORLD='SceneId_WorldMap';PORT='SceneId_NorthroadPortVeylan'
F=[0xb13,0xb14,0xb15,0xb8b,0xb47,0xb8c,0xb8d,0xb8e]; OPP={'LEFT':'RIGHT','RIGHT':'LEFT','UP':'DOWN','DOWN':'UP'}
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--rescue-rigging',action='store_true',help='Round209: additionally earn and verify optional contribution after cargo')
 a=p.parse_args(); assert not a.out.exists()
 if a.rescue_rigging: F.append(0xb95)
 start=json.loads((Path(__file__).parent/'scenarios/pass459/round191-medical-load.json').read_text())['start']; start['flags']+=['0x160','0xb18'];start['clear']+=['0xb8c','0xb95']
 r=Run({'name':'round191-connected-medical-voyage','start':start},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless');r.s=None
 rep=r.rep;rep.update(status='running',observations=[],sailing=[]);i=0
 def step(st):
  nonlocal i
  r.step(i,st);i+=1;r.write_report()
 def state(label,scene,flags,items,coins,mode=0,xy=None):
  st=r.snap(F);st.update(label=label,mode=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0],vials=r.item_count(0xb6));rep['observations'].append(st);r.write_report();r.s.shot(a.out/(label+'.png'))
  assert st['scene']==r.scene_id(scene) and st['mode']==mode and st['vials']==items and st['coins']==coins,st
  assert all(r.flag(f)==v for f,v in flags.items()),st
  if xy:assert max(abs(st[k]-v) for k,v in zip(('x','z'),xy))<=3,st
 def walk(pt,scene,tol=4):step({'walk_to':list(pt),'tol':tol,'budget':100,'expect_scene':scene})
 def talk(actor,shot=None,no=False):
  step({'press':'UP','hold':0.08,'wait':0.4});step({'press':'A','hold':0.12,'wait':1.2});step({'expect':{'dialogue':'open','talk_actor':actor}})
  if shot:step({'shot':shot})
  step({'free':True,'max':40,'shots':True,'reject_menu':True,'wait':2,**({'pre':'RIGHT'} if no else {})})
 def save():step({'native_save':{'flags':[hex(f) for f in F]}});step({'reload':True});r.s.run(60)
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
  state('01-before-cargo',TOWN,{0xb8d:0,0xb8e:0},0,100)
  talk(18,'02-guard');state('03-cargo-earned',TOWN,{0xb8d:1,0xb8e:0},1,100)
  for pt in [(184,208),(184,280),(248,280),(248,344)]:walk(pt,TOWN)
  walk((248,456),WORLD);r.s.run(120);state('04-town-exit',WORLD,{0xb15:0,0xb8d:1},1,100,xy=(5996,2930))
  for pt in [(6168,2932),(6168,2992),(6176,2992),(6176,2996),(6184,2996),(6184,3000),(6192,3000)]:walk(pt,WORLD,1)
  state('05-mainland-berth',WORLD,{0xb15:0,0xb8d:1},1,100,xy=(6192,3000))
  step({'press':'RIGHT','hold':0.06,'wait':0.2})
  step({'press':'A','hold':0.12,'wait':1.5});state('06-boarded',WORLD,{0xb15:0,0xb8d:1},1,100,3,(6216,3000))
  # Exact established outbound route from naval_ship_chart_readback.py.
  r.s.hold(['RIGHT'],240);r.s.run(4);st=r.snap(F);rep['sailing'].append({'leg':'outbound east 240','actual':[st['x'],st['z']]});r.write_report()
  target=(st['x'],st['z']);state('07-mid-voyage',WORLD,{0xb15:0,0xb8d:1},1,100,3,target);save();state('08-sea-continue',WORLD,{0xb15:0,0xb8d:1},1,100,3,target)
  for key,frames in [('RIGHT',1096),('DOWN',740)]:
   r.s.hold([key],frames);r.s.run(1);st=r.snap(F);rep['sailing'].append({'leg':key,'frames':frames,'actual':[st['x'],st['z']]});r.write_report()
  assert max(abs(st[k]-v) for k,v in zip(('x','z'),(7888,3928)))<=4,st
  step({'press':'A','wait':1.5});state('09-veylan-landed',WORLD,{0xb15:1,0xb8d:1},1,100,0,(7912,3928))
  walk((7930,3928),WORLD,3);walk((7930,3956),WORLD,3);walk((7898,3956),PORT,1)
  r.s.run(120);state('10-port-arrival',PORT,{0xb15:1,0xb8d:1,0xb8c:0},1,100)
  for pt in [(152,344),(200,344),(200,284)]:walk(pt,PORT)
  talk(8);state('11-dispatch-paid',PORT,{0xb8d:1,0xb8e:0,0xb8c:1},1,160)
  talk(8);state('12-cargo-paid',PORT,{0xb8d:1,0xb8e:1,0xb8c:1},0,260)
  save();state('13-delivery-continue',PORT,{0xb8d:1,0xb8e:1,0xb8c:1},0,260)
  talk(8,no=True);state('14-no-repeat',PORT,{0xb8d:1,0xb8e:1},0,260)
  if a.rescue_rigging:
   assert r.flag(0xb95)==0
   talk(8,'15-rigging-offer');state('16-rigging-funded',PORT,{0xb8e:1,0xb95:1},0,220)
   save();state('17-rigging-continue',PORT,{0xb8e:1,0xb95:1},0,220)
   talk(8);state('18-rigging-repeat',PORT,{0xb8e:1,0xb95:1},0,220)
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
