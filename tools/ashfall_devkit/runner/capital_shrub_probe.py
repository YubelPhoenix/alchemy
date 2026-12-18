#!/usr/bin/env python3
"""Native controller crossing and exact cell-state comparison for roadside shrubs."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--shrub',type=int,choices=(0,1),default=0);p.add_argument('--control',action='store_true');p.add_argument('--diagonal',action='store_true');p.add_argument('--initial',type=int,default=30000);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 x,z=((17,18),(31,32))[a.shrub];cx=x*16+24;cz=z*16+28
 sc={'name':'capital-shrub','start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth','entrance':1,'xz':[cx-30,cz+8] if a.diagonal else [cx-30,cz],'flags':['0x96f','0x89f']},'steps':[]}
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|a.initial);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(x,z):return sum((list(struct.unpack('<3I',r.g.read(0x02010000+4*(128*(z+j)+x),12))) for j in range(2)),[])
 def observe(label):
  st=r.snap();current=cells(x,z+38);matches=[i for i in range(5) if current==cells(80+i*3,112)] if not a.control else []
  otherx,otherz=((31,32),(17,18))[a.shrub];other=cells(otherx,otherz+38)
  row=dict(label=label,engine=ptr(r.sym['gPlayTimeFrames']),clock=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],current=current,other=other,index=matches[0] if matches else None);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id(sc['start']['scene']);assert a.control or before['index']==2,before
  r.s.run(600);held=observe('held');assert held['engine']-before['engine']==elapsed(before['clock'],held['clock'])==600
  for name,keys in ([('east',['RIGHT','UP']),('west',['LEFT','DOWN'])] if a.diagonal else [('east',['RIGHT']),('west',['LEFT'])]):
   for i in range(36 if a.diagonal else 64):
    r.s.hold(keys,1);row=observe(f'{name}-{i+1:02d}');
    if i%2==0:r.shot(row['label'])
   r.s.run(28);rest=observe(name+'-rest');r.shot(rest['label']);assert rest['current']==before['current'],rest
  r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106);r.s.run(120);paused=observe('paused');r.s.press('B',wait=1.5);observe('resumed');assert not r.flag(0x106);assert elapsed(menu['clock'],paused['clock'])==0
  assert all(q['scene']==before['scene'] and q['other']==before['other'] for q in rows)
  east=[q for q in rows if q['label'].startswith('east-')];west=[q for q in rows if q['label'].startswith('west-')]
  rep.update(east_distance=east[-1]['x']-before['x'],west_distance=east[-1]['x']-west[-1]['x'],east_phases=sorted({q['index'] for q in east if q['index'] is not None}),west_phases=sorted({q['index'] for q in west if q['index'] is not None}),held_engine_frames=held['engine']-before['engine'],held_clock_ticks=elapsed(before['clock'],held['clock']),menu_clock_ticks=elapsed(menu['clock'],paused['clock']))
  assert rep['east_distance']>=(16 if a.diagonal else 48) and rep['west_distance']>=(16 if a.diagonal else 48),rep
  if a.control:assert all(q['current']==before['current'] for q in rows)
  elif a.diagonal:assert 3 in rep['east_phases'] and any(q in rep['west_phases'] for q in (0,1)),rep
  else:assert rep['east_phases']==[2,3] and rep['west_phases']==[0,1,2],rep
  rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','east_distance','west_distance','east_phases','west_phases','held_engine_frames','held_clock_ticks','menu_clock_ticks')},indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
