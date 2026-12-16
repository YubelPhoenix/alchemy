#!/usr/bin/env python3
"""Native relay examination: source-bound pulse focus, original branch, release and strict idle timing."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=('powered','ready','locked','control'),required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 scroot=Path(__file__).parent/'scenarios/pass459/round208';sc=json.loads((scroot/('locked.json' if a.case=='locked' else 'aligned.json')).read_text());sc['name']='relay-cue-'+a.case;sc['steps']=[];sc['start']['xz']=[472,328]
 if a.case=='ready':sc['start']['clear'].remove('0xb94');sc['start']['flags'].append('0xb94')
 r=Run(sc,a.rom,a.elf,'.',a.out,a.base,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(x,z):return list(struct.unpack('<16I',r.g.read(0x02010000+4*(128*z+x),64)))
 def observe(label):
  st=r.snap([0xce7,0xce8,0xce9,0xcea,0xb94]);cur=cells(23,17);base=cells(96,1);lit=cells(96,2);changed=[i for i,(v,b) in enumerate(zip(cur,base)) if v!=b];idx=changed[0] if len(changed)==1 and cur[changed[0]]==lit[changed[0]] else None
  row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),clock=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],flags=st['flags'],coins=st['coins'],open=r.dialogue_open(),index=idx,current=cur,base=base,lit=lit);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(220 if a.case=='ready' else 108);before=observe('before');r.shot('before');assert before['scene']==r.scene_id('SceneId_ObservatoryHall')
  r.s.hold(['UP'],2);r.s.run(4);ready=observe('ready');r.shot('ready')
  # Native input, no event or RAM injection after boot.
  r.s.hold(['A'],1)
  for i in range(60):
   q=observe(f'opening-{i:03d}');r.shot(q['label']);r.s.run(1)
  assert q['open'],'relay examination did not open'
  r.s.run(90);reading=observe('reading');r.shot('reading');assert reading['open']
  r.s.run(120);held=observe('reading-held');assert held['open'] and elapsed(reading['clock'],held['clock'])==0
  if a.case!='control':assert reading['current']==held['current']
  if a.case in ('powered','ready'):
   assert q['index']==reading['index']==held['index']==6,(q,reading,held)
   seq=[v['index'] for v in rows if v['label'].startswith('opening-')]; seq=[n for i,n in enumerate(seq) if i==0 or n!=seq[i-1]]
   assert len(seq)>=2 and seq[-1]==6 and all(abs(x-y)==1 for x,y in zip(seq,seq[1:])),seq
   assert all((v['current'][i]&0xfffff000)==(v['base'][i]&0xfffff000) for v in rows for i in range(16))
  if a.case=='locked':assert reading['index'] is None and reading['current']==before['current']
  for i in range(12):
   if not r.dialogue_open():break
   r.s.press('A',hold=.12,wait=.3);observe(f'advance-{i}')
  assert not r.dialogue_open(),'relay message did not close';r.s.run(15);post=observe('released');r.shot('released')
  for i in range(4,601,4):
   r.s.run(4);q=observe(f'hold-{i:03d}')
   if i<=256 and i%8==0:r.shot(q['label'])
  end=rows[-1];phases=sorted({x['index'] for x in rows if x['label'].startswith('hold-') and x['index'] is not None});assert end['engine']-post['engine']==elapsed(post['clock'],end['clock'])==600,(end['engine']-post['engine'],elapsed(post['clock'],end['clock']))
  if a.case!='locked':assert phases==list(range(16)),phases
  else:assert not phases
  assert all(q['scene']==before['scene'] and q['flags']==before['flags'] and q['coins']==before['coins'] for q in rows)
  assert (post['x'],post['z'])==(ready['x'],ready['z']);r.s.hold(['DOWN'],12);done=observe('walk');r.shot('walk');assert done['z']>post['z']
  rep.update(ok=True,pre_phase=ready['index'],during_phase=reading['index'],opening_phases=[x['index'] for x in rows if x['label'].startswith('opening-')],resume_phases=phases,reading_clock_ticks=elapsed(reading['clock'],held['clock']),held_engine_frames=end['engine']-post['engine'],held_clock_ticks=elapsed(post['clock'],end['clock']),control_returned=True)
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','pre_phase','during_phase','opening_phases','resume_phases','reading_clock_ticks','held_engine_frames','held_clock_ticks','control_returned')},indent=2));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
