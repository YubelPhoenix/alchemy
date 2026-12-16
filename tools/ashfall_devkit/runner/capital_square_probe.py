#!/usr/bin/env python3
"""Existing Eventforge square exchange; ordinary inputs and native speaker/clock checks."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|30120);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 scene='SceneId_NorthroadCaerVareth';sc={'name':'capital-square-exchange','start':{'mode':'diagnostic','scene':scene,'entrance':1,'xz':[136,108],'flags':['0x96f','0x89f']},'steps':[]};r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def observe(label):
  st=r.snap();clock=phase(int.from_bytes(r.g.read(r.sym['gSaveBlock']+8,4),'little'));fw=int.from_bytes(r.g.read(r.sym['gFieldWork'],4),'little'); speaker=int.from_bytes(r.g.read(fw+0x1f4,4),'little'); nxt=int.from_bytes(r.g.read(fw+0x1d8,2),'little');q=dict(label=label,clock=clock,scene=st['scene'],talk=st['talk_actor'],speaker=speaker,next_message=nxt,x=st['x'],z=st['z']);rows.append(q);return q
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id(scene)
  r.s.hold(['UP'],14);r.s.press('A',wait=.8);q=observe('first');r.shot('first');assert q['talk']==16 and q['speaker']==16,q
  r.s.run(120);held=observe('first-held');assert held['talk']==16 and held['speaker']==16 and elapsed(q['clock'],held['clock'])==0; r.shot('first-held')
  for i in range(10):
   r.s.press('A',wait=.3);q=observe(f'advance-{i}')
   if q['speaker']==17 and q['talk']==16:break
  assert q['speaker']==17 and q['talk']==16,q;r.shot('second');r.s.run(120);held=observe('second-held');assert held['speaker']==17 and held['talk']==16 and elapsed(q['clock'],held['clock'])==0;r.shot('second-held')
  for i in range(10):
   r.s.press('A',wait=.3);q=observe(f'finish-{i}')
   if q['talk'] is None:break
  assert q['talk'] is None,q;r.s.run(90);q=observe('released');r.shot('released');r.s.hold(['DOWN'],12);done=observe('walk');r.shot('walk');assert done['z']>q['z'] and elapsed(q['clock'],done['clock'])==12,(q,done)
  rep.update(ok=True,speakers=[16,17],clock_paused=True,control_returned=True)
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','speakers','clock_paused','control_returned')},indent=2));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
