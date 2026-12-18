#!/usr/bin/env python3
"""Read-only optical conduit cycle, native exact cell and frame evidence."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=('control','aligned','locked'),required=True);p.add_argument('--travel',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 scroot=Path(__file__).parent/'scenarios/pass459/round208';sc=json.loads((scroot/('locked.json' if a.case=='locked' else 'aligned.json')).read_text());sc['name']='optical-pulse-'+a.case;sc['steps']=[];r=Run(sc,a.rom,a.elf,'.',a.out,a.base,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(x,z):return list(struct.unpack('<16I',r.g.read(0x02010000+4*(128*z+x),64)))
 def observe(label):
  st=r.snap();current=cells(23,17);base=cells(96,1);lit=cells(96,2);changed=[i for i,(v,b) in enumerate(zip(current,base)) if v!=b];idx=changed[0] if len(changed)==1 and current[changed[0]]==lit[changed[0]] else None
  row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],frame_count=ptr(r.sym['gFrameCount']),current=current,base=base,lit=lit,index=idx);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id('SceneId_ObservatoryHall') and r.flag(0xcea)==(a.case!='locked')
  for i in range(4,601,4):
   r.s.run(4);row=observe('hold-%03d'%i)
   if i<=256 and i%8==0:r.shot(row['label'])
  end=rows[-1];held=rows[:];r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106);r.s.run(120);paused=observe('paused');r.s.press('B',wait=1.5);res=observe('resumed');assert not r.flag(0x106)
  assert all(q['scene']==before['scene'] and q['x']==before['x'] and q['z']==before['z'] for q in held)
  rep.update(held_engine_frames=end['engine']-before['engine'],held_clock_ticks=elapsed(before['phase'],end['phase']),menu_clock_ticks=elapsed(menu['phase'],paused['phase']),phases=sorted({q['index'] for q in held if q['index'] is not None}),sample_count=len(held));assert rep['held_engine_frames']==rep['held_clock_ticks']==600 and rep['menu_clock_ticks']==0
  if a.case=='aligned':
   assert rep['phases']==list(range(16));assert all(q['index'] is not None and all((v&0xfffff000)==(b&0xfffff000) for v,b in zip(q['current'],q['base'])) for q in held)
   assert all(q['index'] in {15-(((q['frame_count']-d)>>4)&15) for d in range(4)} for q in held)
  elif a.case=='control':assert all(q['current']==q['base'] for q in held)
  else:assert all(q['current']==before['current'] and q['index'] is None for q in held)
  if a.travel:
   assert a.case!='locked'; travel=[observe('travel-start')]
   for name,keys,count in [('north',['UP'],48),('south',['DOWN'],48),('northeast',['UP','RIGHT'],64),('southwest',['DOWN','LEFT'],64)]:
    r.s.hold(keys,count);r.s.run(6);row=observe('travel-'+name);travel.append(row);r.shot(row['label']);assert row['scene']==before['scene'] and r.flag(0xcea)
   assert travel[1]['z']<272 and travel[2]['z']>288 and travel[3]['z']<272 and travel[4]['z']>288,[(v['x'],v['z']) for v in travel]
   rep['travel']=[{k:v[k] for k in ('label','scene','x','z','index')} for v in travel]
  rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps(rep,indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
