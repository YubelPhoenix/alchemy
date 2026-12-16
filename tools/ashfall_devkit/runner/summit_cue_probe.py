#!/usr/bin/env python3
"""Read-only native verification of Eventforge's scoped summit environmental cue."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--control',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sc=json.loads((Path(__file__).parent/'scenarios/pass459/round174-observatory-summit-record.json').read_text());sc['name']='summit-record-cue';sc['steps']=[]
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|30000);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(z):return b''.join(r.g.read(0x02010000+4*128*(z+j),128) for j in range(2))
 def observe(label):
  st=r.snap([0xce7,0xce8,0xce9,0xcea,0xceb,0xcef,0xcf0]);cur=cells(27);matches=[i for i in range(4) if cur==cells(100+i*2)];row=dict(label=label,frame=r.s.frames,clock=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],y=st['y'],z=st['z'],flags=st['flags'],coins=st['coins'],open=r.dialogue_open(),index=matches[0] if len(matches)==1 else None,current=cur.hex());rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');assert before['scene']==r.scene_id('SceneId_ObservatorySummit')
  r.s.press('LEFT',hold=.07,wait=.1);r.shot('approach');ready=observe('ready')
  # Ensure the daytime effect is actually active before the cue is acquired.
  for i in range(16):
   if a.control or ready['index'] in (1,2,3):break
   r.s.run(4);ready=observe(f'await-active-{i}')
  assert a.control or ready['index'] in (1,2,3),ready
  r.shot('active-before');r.s.press('A',hold=.15,wait=.6)
  for i in range(30):
   q=observe(f'opening-{i}');
   if q['open']:break
   r.s.run(4)
  assert q['open'],'record did not open';r.s.run(90);reading=observe('reading');r.shot('reading');assert reading['open']
  r.s.run(120);held=observe('reading-held');assert held['open'] and elapsed(reading['clock'],held['clock'])==0 and reading['current']==held['current']
  if not a.control:assert q['index']==reading['index']==held['index']==0,'cue did not clear background'
  for i in range(12):
   if not r.dialogue_open():break
   r.s.press('A',hold=.12,wait=.5);observe(f'advance-{i}')
  assert not r.dialogue_open(),'record did not close';r.s.run(30);post=observe('released');r.shot('released')
  for i in range(4,129,4):r.s.run(4);observe(f'resume-{i}')
  phases=sorted({x['index'] for x in rows if x['label'].startswith('resume-') and x['index'] is not None})
  if not a.control:assert phases==[0,1,2,3],phases
  assert all(q['scene']==before['scene'] and q['flags']==before['flags'] and q['coins']==before['coins'] for q in rows)
  assert (post['x'],post['y'],post['z'])==(ready['x'],ready['y'],ready['z']);rep.update(pre_phase=ready['index'],during_phase=reading['index'],resume_phases=phases,reading_clock_ticks=elapsed(reading['clock'],held['clock']),ok=True)
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','pre_phase','during_phase','resume_phases','reading_clock_ticks')},indent=2));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
