#!/usr/bin/env python3
"""Seeded native optical shaft diagnostic; ordinary input/read-only bus."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=('control','aligned','locked','locked-control'),required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 locked=a.case.startswith('locked'); lit=a.case=='aligned'; candidate=a.case in ('aligned','locked')
 scroot=Path(__file__).parent/'scenarios/pass459/round208';sc=json.loads((scroot/('locked.json' if locked else 'aligned.json')).read_text());sc['name']='optical-shaft-'+a.case;sc['steps']=[];sc['start']['xz']=[608,112]
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|30000);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(x,z):return list(struct.unpack('<3I',r.g.read(0x02010000+4*(128*z+x),12)))
 def observe(label):
  st=r.snap();current=sum((cells(39,z) for z in range(5,8)),[]);donor=sum((cells(x,3) for x in (96,99,102)),[])
  row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],current=current,donor=donor);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id('SceneId_ObservatoryHall') and r.flag(0xce8)==(not locked)
  for i in range(12,601,12):
   r.s.run(12);row=observe('hold-%03d'%i)
   if i in (120,240,600):r.shot(row['label'])
  end=rows[-1];held=rows[:];r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106);r.shot('menu');r.s.run(120);paused=observe('paused');r.s.press('B',wait=1.5);observe('resumed');assert not r.flag(0x106)
  assert all(q['scene']==before['scene'] and q['x']==before['x'] and q['z']==before['z'] and q['current']==before['current'] for q in held)
  rep.update(held_engine_frames=end['engine']-before['engine'],held_clock_ticks=elapsed(before['phase'],end['phase']),menu_clock_ticks=elapsed(menu['phase'],paused['phase']),shaft_cells=before['current'],donor_cells=before['donor']);assert rep['held_engine_frames']==rep['held_clock_ticks']==600 and rep['menu_clock_ticks']==0
  if lit:assert before['current']==before['donor'] and any(v&4095 for v in before['donor'])
  if candidate and locked:assert before['current']!=before['donor']
  travel=[observe('travel-start')];r.shot('travel-start')
  for name,keys,count in [('east',['RIGHT'],48),('west',['LEFT'],48),('northeast',['UP','RIGHT'],32),('southwest',['DOWN','LEFT'],32)]:
   for i in range(0,count,4):
    r.s.hold(keys,4);row=observe(f'{name}-{i+4:02}');r.shot(row['label']);assert row['scene']==before['scene'] and row['current']==before['current']
   r.s.run(6);row=observe('travel-'+name);travel.append(row);r.shot(row['label'])
  rep['travel']=[{k:v[k] for k in ('label','scene','x','z')} for v in travel];rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps(rep,indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
