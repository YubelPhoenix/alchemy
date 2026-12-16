#!/usr/bin/env python3
"""Exact native canopy state and traversal check, seeded ordinary field diagnostic."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp


def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--initial',type=int,default=30000);p.add_argument('--xz',type=int,nargs=2,default=[48,116]);p.add_argument('--walk-frames',type=int,default=24);p.add_argument('--control',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sc={'name':'capital-canopy','start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth','entrance':1,'xz':a.xz,'flags':['0x96f','0x89f']},'steps':[]}
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|a.initial);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(x,z):return sum((list(struct.unpack('<3I',r.g.read(0x02010000+4*(128*(z+j)+x),12))) for j in range(3)),[])
 def observe(label):
  st=r.snap();current=cells(3,5); matches=[i for i in range(3) if current==cells(80+i*3,100)]
  row=dict(label=label,engine=ptr(r.sym['gPlayTimeFrames']),clock=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],y=st['y'],z=st['z'],current=current,index=matches[0] if len(matches)==1 else None);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id(sc['start']['scene']),before
  for i in range(4,601,4):
   r.s.run(4);row=observe(f'hold-{i:03d}');
   if i%60==0:r.shot(row['label'])
  held=rows[:];end=held[-1];rep.update(held_engine_frames=end['engine']-before['engine'],held_clock_ticks=elapsed(before['clock'],end['clock']),phases=sorted({q['index'] for q in held if q['index'] is not None}));assert rep['held_engine_frames']==rep['held_clock_ticks']==600,rep
  assert all(q['scene']==before['scene'] and (q['x'],q['y'],q['z'])==(before['x'],before['y'],before['z']) for q in held)
  if a.control:assert all(q['current']==before['current'] for q in held)
  else:
   def expected(t):
    d=6-t*6//10800 if t<10800 else 0 if t<64800 else (t-64800)*6//10800 if t<75600 else 6
    return 2 if d<2 else 1 if d<4 else 0
   assert all(q['index']==expected(q['clock']) for q in held),rep
  r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106);r.s.run(120);paused=observe('paused');r.s.press('B',wait=1.5);observe('resumed');assert not r.flag(0x106);rep['menu_clock_ticks']=elapsed(menu['clock'],paused['clock']);assert rep['menu_clock_ticks']==0 and menu['current']==paused['current']
  for name,keys,count in [('east',['RIGHT'],a.walk_frames),('west',['LEFT'],a.walk_frames),('north',['UP'],12),('south',['DOWN'],12)]:
   for i in range(0,count,4):
    r.s.hold(keys,4);row=observe(f'{name}-{i+4:02d}');r.shot(row['label']);assert row['scene']==before['scene']
  rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','held_engine_frames','held_clock_ticks','phases','menu_clock_ticks')},indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
