#!/usr/bin/env python3
"""Continue the native mainland return save, enter Lalivero, exit and reboard.
No fixture edits: the prerequisite save is the actual prior chart voyage save.
"""
import argparse, json, hashlib
from pathlib import Path
from ashfall_runner import Run
from aja_combat_trace import menu_actor
from battle_readback import read_battle_snapshot

F=[0xb13,0xb14,0xb15]; WORLD='SceneId_WorldMap'; TOWN='SceneId_Lalivero'
LAND=(6192,3000); WATER=(6216,3000)

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('rom','elf','base-save','out'): p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args(); assert not a.out.exists()
 sc=dict(name='owned mainland ship ordinary Lalivero town return',start=dict(mode='existing-save',scene=WORLD,boot_inputs=['START','START']+['A']*30,boot_wait=.4))
 r=Run(sc,a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless');r.s=None
 rep=r.rep;rep.update(status='running',observations=[],base_save_sha256=hashlib.sha256(a.base_save.read_bytes()).hexdigest())
 def state(label,scene=WORLD,mode=0,xy=None):
  st=r.snap(F);st['mode']=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0];st['label']=label
  rep['observations'].append(st);r.write_report();r.s.shot(a.out/(label+'.png'))
  assert st['scene']==r.scene_id(scene) and st['mode']==mode,st
  assert [r.flag(f) for f in F]==[1,1,0],st
  if xy:assert max(abs(st[k]-v) for k,v in zip(('x','z'),xy))<=2,st
  return st
 def walk(pt,scene=WORLD,tol=3):
  source=r.snap()['scene'];target=r.scene_id(scene)
  for _ in range(6):
   st=r.walk(*pt,tol=tol,budget=80);r.s.run(120)
   settled=r.snap(F);rep['steps'].append({'target':list(pt),'early':{k:v for k,v in st.items() if not k.startswith('_')},'settled':{k:v for k,v in settled.items() if not k.startswith('_')}});r.write_report()
   if settled['scene']==target and (source!=target or max(abs(settled[k]-v) for k,v in zip(('x','z'),pt))<=tol):return
   if settled['scene']==510:
    encounter={'initial':read_battle_snapshot(r.g,r.sym),'escape_attempts':0};rep.setdefault('encounters',[]).append(encounter);r.write_report()
    for i in range(1600):
     if r.snap()['scene']!=510:break
     if menu_actor(r)==-1 and encounter['escape_attempts']<6:
      r.s.press('RIGHT',wait=.2,hold=.1);r.s.press('A',wait=.6,hold=.1);encounter['escape_attempts']+=1
      r.s.shot(a.out/('escape-%d-%d.png'%(len(rep['encounters']),encounter['escape_attempts'])))
     else:
      r.s._cmd('keys '+str(1 if i%3==0 else 0));r.s.run(12)
    r.s._cmd('keys 0');r.s.run(120)
    encounter['return']=r.snap(F);r.write_report()
    assert encounter['return']['sequence_result']==999 and r.snap()['scene']==source and [r.flag(f) for f in F]==[1,1,0],encounter['return']
   elif settled['scene']!=source:break
  raise AssertionError(('walk failed',pt,scene,rep['steps'][-1]))
 def chart(label):
  import struct
  r.s.press('R',2);idx=struct.unpack('<H',r.g.read(r.sym['gMapGridCellBuffer'],2))[0];off=struct.unpack('<H',r.g.read(r.sym['gVramCacheEntries']+4*idx+2,2))[0];tile=(off>>5)+4
  expected=struct.pack('<8I',0x00001000,0x0001f100,0x001ff100,0x01fff100,0x11111111,0x1ffffff1,0x01111110,0)
  assert r.g.read(0x06010000+tile*32,32)==expected
  entries=[struct.unpack_from('<HHH',r.g.read(0x07000000,1024),i) for i in range(0,1024,8)]
  hits=[(a1&511,a0&255) for a0,a1,a2 in entries if a2&1023==tile and (a0&0x300)!=0x200 and not(a0&0xc00)]
  assert hits==[(123,31)],hits
  r.s.hold(['DOWN'],36);r.s.run(6);r.s.shot(a.out/(label+'.png'));r.s.press('B',2)
  rep.setdefault('charts',[]).append({'label':label,'marker':hits});r.write_report()
 path=[(6184,3000),(6184,2996),(6176,2996),(6176,2992),(6168,2992),(6168,2932),(5996,2930)]
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);state('01-native-home',xy=LAND)
  for pt in path:walk(pt)
  chart('02-inland-chart');walk((5996,2900),TOWN);r.s.run(120);state('03-town-arrival',TOWN)
  r.step(90,{'native_save':{'flags':[hex(n) for n in F]}});r.step(91,{'reload':True});r.s.run(60);state('04-town-continue',TOWN)
  walk((248,440),WORLD);r.s.run(120);state('05-world-exit',xy=(5996,2930));chart('06-exit-chart')
  for pt in reversed(path[:-1]):walk(pt)
  walk(LAND,tol=1);state('07-returned-hull',xy=LAND);r.s.press('A',.8);state('08-reboarded',mode=3,xy=WATER)
  r.step(100,{'native_save':{'flags':[hex(n) for n in F]}});r.step(101,{'reload':True});r.s.run(60);state('09-sea-continue',mode=3,xy=WATER)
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
