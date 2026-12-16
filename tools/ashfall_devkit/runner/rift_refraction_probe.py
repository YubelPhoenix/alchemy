#!/usr/bin/env python3
"""Read-only native Nexus refraction and controller traversal diagnostic."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--control',action='store_true');p.add_argument('--joined',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sc=json.loads((Path(__file__).parent/'scenarios/pass459/round210-nexus-locked.json').read_text());sc['name']='nexus-refraction';sc['steps']=[];sc['start']['xz']=[320,560]
 if a.joined:sc['start']['flags']+=['0xb6e','0xb6f'];sc['start']['clear']=[x for x in sc['start']['clear'] if x not in ('0xb6e','0xb6f')]
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|30000);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(x,z):return sum((list(struct.unpack('<2I',r.g.read(0x02010000+4*(128*(z+j)+x),8))) for j in range(4)),[])
 def observe(label):
  st=r.snap();current=cells(19,33);donors=[cells(80+i*2,104) for i in range(8)];matches=[i for i,v in enumerate(donors) if current==v];row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),clock=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],current=current,index=matches[0] if len(matches)==1 else None,flags=[r.flag(0xb6e),r.flag(0xb6f)]);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id('SceneId_UmbralNexus') and before['flags']==[a.joined,a.joined]
  for i in range(4,601,4):
   r.s.run(4);row=observe(f'hold-{i:03d}');
   if i<=256 and i%8==0:r.shot(row['label'])
  held=rows[:];end=held[-1];rep.update(held_engine_frames=end['engine']-before['engine'],held_clock_ticks=elapsed(before['clock'],end['clock']),phases=sorted({q['index'] for q in held if q['index'] is not None}));assert rep['held_engine_frames']==rep['held_clock_ticks']==600,rep
  assert all(q['scene']==before['scene'] and q['x']==before['x'] and q['z']==before['z'] and q['flags']==before['flags'] and all((v&0xfffff000)==(b&0xfffff000) for v,b in zip(q['current'],before['current'])) for q in held)
  if a.control:assert all(q['current']==before['current'] for q in held)
  else:
   assert rep['phases']==list(range(8)) and all(q['index'] is not None for q in held)
   seq=[q['index'] for i,q in enumerate(held) if i==0 or q['index']!=held[i-1]['index']];assert all(b==(a+1)%8 for a,b in zip(seq,seq[1:]));rep['phase_order']=seq
  r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106);r.shot('menu');r.s.run(120);paused=observe('paused');r.s.press('B',wait=1.5);observe('resumed');assert not r.flag(0x106);rep['menu_clock_ticks']=elapsed(menu['clock'],paused['clock']);assert rep['menu_clock_ticks']==0 and menu['current']==paused['current']
  travel=[observe('travel-start')];r.shot('travel-start')
  for name,keys,count in [('north',['UP'],48),('south',['DOWN'],48),('northeast',['UP','RIGHT'],32),('southwest',['DOWN','LEFT'],32)]:
   for i in range(0,count,4):
    r.s.hold(keys,4);row=observe(f'{name}-{i+4:02}');r.shot(row['label']);assert row['scene']==before['scene'] and row['flags']==before['flags']
   r.s.run(6);row=observe('travel-'+name);travel.append(row);r.shot(row['label'])
  rep['travel']=[{k:v[k] for k in ('label','scene','x','z')} for v in travel];rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','held_engine_frames','held_clock_ticks','phases','menu_clock_ticks','travel')},indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
