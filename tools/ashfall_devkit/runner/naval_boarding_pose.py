#!/usr/bin/env python3
"""Diagnostic authorization; native controller input and read-only bus."""
import argparse, struct
from pathlib import Path
from ashfall_runner import Run

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for key in ('rom','elf','base-save','out'): p.add_argument('--'+key,type=Path,required=True)
 a=p.parse_args(); assert not a.out.exists()
 flags=['0x161','0x111','0x845','0x847','0x89e','0x96f','0x89f','0x8e2','0x9a7','0x9ba','0xb13']
 r=Run(dict(name='relief vessel native jump animation',start=dict(mode='diagnostic',scene='SceneId_WorldMap',entrance=30,xz=[6192,3000],flags=flags,clear=['0xb14','0xb15','0xb40'])),a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
 r.rep.update(status='running',observations=[]); r.s=None
 def ptr(addr):
  x=int.from_bytes(r.g.read(addr,4),'little'); assert 0x02000000<=x<0x02040000,x; return x
 def state(label):
  s=r.snap([0xb13,0xb14,0xb15,0xb40]); actor=ptr(ptr(r.sym['gFieldWork'])+0x14); sprite=ptr(actor+0x50); anim=ptr(sprite+0x28)
  x,y,z=struct.unpack('<iii',r.g.read(actor+8,12)); pool=ptr(r.sym['gActors']); raw=r.g.read(pool,64*0x70)
  hulls=[i for i in range(64) if int.from_bytes(raw[i*0x70:i*0x70+4],'little') and int.from_bytes(raw[i*0x70+0x4c:i*0x70+0x50],'little')==0x4e41564c]
  d=dict(label=label,mode=r.g.read(r.sym['gSaveBlock']+0x1f2,1)[0],x=x/65536,y=y/65536,z=z/65536,pose=r.g.read(sprite+0x24,1)[0],sprite=int.from_bytes(r.g.read(anim,2),'little'),frame=r.g.read(anim+0x16,1)[0],hulls=hulls,menu=r.flag(0x106))
  assert s['scene']==r.scene_id('SceneId_WorldMap');r.rep['observations'].append(d);r.write_report();r.s.shot(a.out/(label+'.png'));return d
 def transition(label,mode,end,x):
  r.s.hold(['A'],2);r.s.run(1); first=state(label+'-spring'); assert first['mode']==mode and first['pose']==6 and first['sprite']==0 and len(first['hulls'])==1,first
  r.s.hold(['START','RIGHT'],9);mid=state(label+'-leap');assert mid['mode']==mode and mid['pose']==7 and mid['sprite']==0 and mid['y']>0 and mid['menu']==0 and mid['z']==3000,mid
  r.s.run(10);late=state(label+'-landing-pose');assert late['mode']==mode and late['pose']==6,late
  r.s.run(20);done=state(label+'-stable');assert done['mode']==end and done['x']==x and done['y']==0 and done['z']==3000 and done['sprite']==(161 if end==3 else 0) and len(done['hulls'])==(0 if end==3 else 1),done
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
  assert state('01-unowned')['mode']==0
  r.s.press('A',.8);assert r.flag(0xb14)==1
  transition('02-board',4,3,6216)
  r.step(90,{'native_save':{'flags':['0xb13','0xb14']}});r.step(91,{'reload':True});r.s.run(60)
  d=state('03-sea-continue');assert d['mode']==3 and d['sprite']==161 and not d['hulls'] and d['x']==6216,d
  transition('04-disembark',5,0,6192)
  r.step(92,{'native_save':{'flags':['0xb13','0xb14']}});r.step(93,{'reload':True});r.s.run(60)
  d=state('05-land-continue');assert d['mode']==0 and d['sprite']==0 and len(d['hulls'])==1 and d['x']==6192,d
  transition('06-reboard',4,3,6216)
  r.rep.update(ok=True,status='passed')
 except Exception as e:
  r.rep.update(ok=False,status='failed',error=repr(e));print(repr(e),flush=True)
  if r.s:
   try:r.s.shot(a.out/'failure.png')
   except Exception:pass
 finally:
  r.write_report()
  if r.s:r.s.stop()
 return int(not r.rep['ok'])
if __name__=='__main__':raise SystemExit(main())
