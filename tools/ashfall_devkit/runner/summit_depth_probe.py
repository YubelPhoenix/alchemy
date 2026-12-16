#!/usr/bin/env python3
"""Exact-build summit BG1 layer, heat-shimmer, camera and clock probe."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--night',action='store_true');p.add_argument('--control',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sc=json.loads((Path(__file__).parent/'scenarios/pass459/round174-observatory-summit-record.json').read_text());sc['name']='summit-depth';sc['steps']=[];sc['start']['xz']=[248,200];sc['start']['entrance']=1
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|(90000 if a.night else 30000));sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(z):return sum((list(struct.unpack('<32I',r.g.read(0x02010000+4*128*(z+j),128))) for j in range(2)),[])
 def observe(label):
  st=r.snap();grid=ptr(r.sym['gMapGridWork']);raw=r.g.read(grid,0x194);view=struct.unpack_from('<2i',raw,0xe4);layers=[list(struct.unpack_from('<8i',raw,0x104+i*0x30)) for i in range(3)];current=cells(27);matches=[i for i in range(4) if current==cells(100+i*2)];row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),clock=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],y=st['y'],z=st['z'],view=view,layers=layers,current=current,index=matches[0] if len(matches)==1 else None);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id('SceneId_ObservatorySummit'),before
  for i in range(4,601,4):
   r.s.run(4);row=observe(f'hold-{i:03d}');
   if i<=192 and i%8==0:r.shot(row['label'])
  held=rows[:];end=held[-1];rep.update(held_engine_frames=end['engine']-before['engine'],held_clock_ticks=elapsed(before['clock'],end['clock']),phases=sorted({q['index'] for q in held if q['index'] is not None}));assert rep['held_engine_frames']==rep['held_clock_ticks']==600,rep
  assert all(q['scene']==before['scene'] and (q['x'],q['y'],q['z'])==(before['x'],before['y'],before['z']) for q in held)
  if a.control or a.night:assert all(q['current']==before['current'] for q in held)
  else:assert set(rep['phases'])=={0,1,2,3},rep
  r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106);r.shot('menu');r.s.run(120);paused=observe('paused');r.s.press('B',wait=1.5);observe('resumed');assert not r.flag(0x106);rep['menu_clock_ticks']=elapsed(menu['clock'],paused['clock']);assert rep['menu_clock_ticks']==0 and menu['current']==paused['current']
  for name,keys,count in [('east',['RIGHT'],24),('west',['LEFT'],24),('south',['DOWN'],32),('north',['UP'],32)]:
   for i in range(0,count,4):
    r.s.hold(keys,4);row=observe(f'{name}-{i+4:02d}');r.shot(row['label']);assert row['scene']==before['scene']
  assert all(q['layers'][0][4:6]==q['layers'][1][4:6]==[65536,65536] and q['layers'][2][4:6]==[49152,49152] for q in rows),'parallax scale mismatch'
  rep['camera_span']=[max(q['view'][i] for q in rows)-min(q['view'][i] for q in rows) for i in range(2)];rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','held_engine_frames','held_clock_ticks','phases','menu_clock_ticks','camera_span')},indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
