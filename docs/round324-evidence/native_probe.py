import argparse,hashlib,json
from pathlib import Path
from ashfall_runner import Run
from headless.headless_driver import HeadlessSession
import pathing

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def execute(shadow,out,nm,host,rom_hash,elf_hash,answer):
 shadow=Path(shadow).resolve();out=Path(out).resolve();assert not out.exists();assert shadow!=Path('/tmp/ashfall') and not shadow.is_relative_to(Path('/tmp/ashfall'))
 b=shadow/'out/tbs-en';rom=b/'tbs-en.gba';elf=b/'tbs-en.elf';assert sha(rom)==rom_hash and sha(elf)==elf_hash
 pathing.ROOT=shadow;pathing._MAPS.clear();run=Run({'name':'r324-eventforge'},rom,elf,'.',out,'.','headless',nm_tool=nm)
 rep=dict(scope='detached native diagnostic, ordinary inputs, read-only actor observations, no save injection',answer=answer,rom_sha256=rom_hash,elf_sha256=elf_hash,steps=[],ok=False)
 with HeadlessSession(rom,out/'session',host=host) as s:
  run.s=s;run.g=s.gdb()
  def positions():return {str(i):run.actor_position(i) for i in [8,9,10]}
  def record(name,cond=lambda st,actors:True):
   st=run.snap([0x104,0x106]);actors=positions();p=out/(name+'.png');s.frame(p);ok=bool(cond(st,actors));rep['steps'].append(dict(name=name,state=st,actors=actors,frame=s.frames,frame_sha256=sha(p),ok=ok));print(name,ok,st,actors,flush=True);assert ok,name
  def walk(x,z):run.step(len(rep['steps']),{'walk_to':[x,z],'map':'fab_df_furnished_review_f1','avoid':[[168,568],[168,520],[216,520]],'avoid_behaviors':list(range(1,240)),'tol':2,'budget':80})
  def actors_at(a,b):return all(abs(actual-want)<=1 for actual,want in zip(positions()['9']+positions()['10'],a+b))
  try:
   s.run(300);record('entry',lambda st,a:st['scene']==312 and a['8']==[168,568] and actors_at([168,520],[216,520]))
   walk(232,520);s.run(15);s.hold(['LEFT'],20);s.run(15);record('approach',lambda st,a:abs(st['x']-232)<=6 and abs(st['z']-520)<=3 and st['facing']==32768)
   s.hold(['A'],1);s.run(15);record('movement-start',lambda st,a:run.flag(0x104) and not run.flag(0x106))
   s.run(12);record('leader-movement')
   s.run(24);record('camera-and-walk')
   s.run(180);record('offer',lambda st,a:run.dialogue_open() and actors_at([152,520],[200,520]) and abs(st['x']-232)<=1 and abs(st['z']-504)<=1)
   if answer=='no':s.press('RIGHT',0.25,hold=0.08)
   s.hold(['A'],1);s.run(18);record('branch-motion')
   s.run(140);record('branch-dialogue',lambda st,a:run.dialogue_open() and (actors_at([152,488],[200,488]) if answer=='yes' else actors_at([152,520],[200,520])))
   run.step(len(rep['steps']),{'free':True,'reject_menu':True,'max':30});s.run(120)
   record('return',lambda st,a:not run.dialogue_open() and actors_at([168,520],[216,520]) and abs(st['x']-232)<=1 and abs(st['z']-504)<=1)
   s.hold(['LEFT'],8);s.run(12);record('control-restored',lambda st,a:st['x']<232 and not run.flag(0x104) and actors_at([168,520],[216,520]));rep['ok']=True
  except Exception as e:rep['error']=repr(e);s.frame(out/'failure.png');print(repr(e),flush=True)
  finally:rep['timeline']=s.timeline;rep['receipts']=run.rep['steps'];(out/'review.json').write_text(json.dumps(rep,indent=2,default=str)+'\n')
 return rep
if __name__=='__main__':
 p=argparse.ArgumentParser();
 for arg in ('shadow','out','nm','host','rom-hash','elf-hash'):p.add_argument('--'+arg,required=True)
 p.add_argument('--answer',choices=['yes','no'],required=True);a=p.parse_args();r=execute(a.shadow,a.out,a.nm,a.host,a.rom_hash,a.elf_hash,a.answer);raise SystemExit(not r['ok'])
