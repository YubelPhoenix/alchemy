#!/usr/bin/env python3
"""Earn final lens with native Reveal, then verify the existing optical runtime across Save/Continue."""
import argparse,gzip,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sc=json.loads((Path(__file__).parent/'scenarios/pass459/round190/reveal.json').read_text());sc['name']='optical-worldstate-earned-last-lens';steps=sc['steps'];sc['steps']=[]
 r=Run(sc,a.rom,a.elf,'.',a.out,a.base,'headless');r.s=None;rep=r.rep;rep['ok']=False;rows=[]
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(x,z):return list(struct.unpack('<16I',r.g.read(0x02010000+4*(128*z+x),64)))
 def sample(label):
  st=r.snap();current=cells(23,17);base=cells(96,1);lit=cells(96,2);changed=[i for i,(v,b) in enumerate(zip(current,base)) if v!=b];idx=changed[0] if len(changed)==1 and current[changed[0]]==lit[changed[0]] else None
  row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],current=current,base=base,lit=lit,index=idx);rows.append(row);return row
 def hold(label,powered):
  r.s.run(60);before=sample(label+'-start');r.shot(label+'-start');ss=[before]
  for i in range(4,601,4):
   r.s.run(4);ss.append(sample(label+'-%03d'%i))
   if i%16==0 and i<=256:r.shot(label+'-%03d'%i)
  end=ss[-1];phases=sorted({q['index'] for q in ss if q['index'] is not None});result=dict(engine=end['engine']-before['engine'],clock=elapsed(before['phase'],end['phase']),phases=phases,samples=len(ss),x=before['x'],z=before['z']);rep.setdefault('holds',{})[label]=result
  assert result['engine']==result['clock']==600,result
  assert all(q['scene']==r.scene_id('SceneId_ObservatoryHall') and q['x']==before['x'] and q['z']==before['z'] for q in ss)
  assert r.flag(0xcea)==powered
  if powered:assert phases==list(range(16)) and all(q['index'] is not None and all((v&0xfffff000)==(b&0xfffff000) for v,b in zip(q['current'],q['base'])) for q in ss),result
  else:assert not phases and all(q['current']==before['current'] for q in ss),result
 def walk(x,z):
  st=r.walk(x,z,tol=4,budget=180);assert st['scene']==r.scene_id('SceneId_ObservatoryHall') and abs(st['x']-x)<=4 and abs(st['z']-z)<=4,st
 try:
  r.make_save();r.start_session(r.save);r.boot();assert not r.flag(0xcea) and r.flag(0xce7) and r.flag(0xce8) and not r.flag(0xce9)
  hold('locked',False)
  for i,st in enumerate(steps):r.step(i,st)
  assert r.flag(0xce9) and r.flag(0xcea);walk(648,280);walk(440,280);hold('earned',True)
  r.step(100,{'native_save':{'flags':['0xce7','0xce8','0xce9','0xcea']}});r.step(101,{'reload':{'scene':'SceneId_ObservatoryHall','flags':{'0xce7':1,'0xce8':1,'0xce9':1,'0xcea':1}}});hold('continued',True)
  walk(280,280);walk(280,72)
  r.step(102,{'until':{'scene':'SceneId_ObservatoryAscent','flags':{'0xcea':1}},'press':'UP','hold':0.32,'wait':0.5,'max':20});r.shot('ascent-transfer')
  st=r.walk(168,296,tol=5,budget=80);assert st['scene']==r.scene_id('SceneId_ObservatoryAscent'),st
  r.step(103,{'until':{'scene':'SceneId_ObservatoryHall','flags':{'0xcea':1}},'press':'DOWN','hold':0.32,'wait':0.5,'max':20});r.shot('hall-return')
  walk(280,280);walk(440,280);hold('returned',True)
  rep['ok']=True
 except Exception as e:
  import traceback;traceback.print_exc();rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json.gz').write_bytes(gzip.compress(json.dumps(rows).encode()));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','holds','status')},indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
