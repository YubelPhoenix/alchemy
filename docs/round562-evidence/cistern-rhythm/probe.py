import json,struct,argparse
from pathlib import Path
from ashfall_runner import Run
from battle_controller import BattleReader
from tactical_probe import menu,select,tap
from battle_readback import read_battle_snapshot

def main():
 p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path);p.add_argument('--rounds',type=int,default=8);p.add_argument('--seal',action='store_true');p.add_argument('--heal',action='store_true');p.add_argument('--base',default='/mnt/data/r562-beast/strong.sav');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 repo=Path('/mnt/data/ashfall');rom=repo/'out/tbs-en/tbs-en.gba';elf=rom.with_suffix('.elf');sc=json.loads(Path('/mnt/data/r562-beast/entry-long.json').read_text());sc['name']='Cistern Beast guard-cycle diagnostic'
 r=Run(sc,rom,elf,'.',a.out,a.base,'headless');r.s=None;rep=r.rep;rep.update(ok=False,rounds=[],classification='seeded strong party; ordinary controller inputs and read-only native battle data; not natural-level balance')
 try:
  r.make_save();r.start_session(r.save);r.boot();reader=BattleReader(r.g,r.sym)
  for i,s in enumerate(sc['steps']):r.step(i,s)
  def wait_party():
   for _ in range(600):
    if menu(reader)['phase']=='party':
     r.s.run(24)
     if menu(reader)['phase']=='party':return
    tap(r.s,'A',.15)
   raise RuntimeError('party menu not reached')
  def observe():
   w=reader._ptr('gBattleWork');e=reader._ptr('gEnemyUnits');turn=r.g.read(w+0x654,0x64);raw=r.g.read(e,0x14c)
   return dict(frame=r.s.frames,unit=turn[0],ability=struct.unpack_from('<I',turn,0x4c)[0],command=struct.unpack_from('<h',turn,0x48)[0],hp=struct.unpack_from('<h',raw,0x38)[0],pp=struct.unpack_from('<h',raw,0x3a)[0],seal=raw[0x13d],memory=struct.unpack_from('<I',raw,0x120)[0])
  wait_party()
  for n in range(1,a.rounds+1):
   start=observe();r.shot(f'round-{n:02}-start');tap(r.s,'A',.5);cmd=[]
   for j in range(12):
    m=menu(reader)
    if m['phase']!='member':break
    request='defend'
    actor=m['actor']
    wanted=121 if a.seal and actor==2 and n in (3,4,7,8) else None
    if a.heal and actor==3 and min(x['hp']/x['hp_max'] for x in reader.snapshot()['party'] if x['hp']>0)<.65:
     wanted=97 # Wish Well or Wish; choose actual available below
    if wanted is not None:
     tap(r.s,'RIGHT');tap(r.s,'A',.65);lst=menu(reader)
     assert lst['phase']=='submenu' and lst['actor']==actor,lst
     available=lst['abilities'];print('native list',actor,available,flush=True)
     if wanted==97:
      wanted=next((x for x in (98,97,96) if x in available),None)
     if wanted in available:request=f'psy:{available.index(wanted)}'
     elif actor==2:raise ValueError('Bind unavailable')
     tap(r.s,'B',.45)
     # B returns to the member row with Psynergy highlighted. Move to Attack.
     tap(r.s,'LEFT',.3)
     assert menu(reader)['phase']=='member',menu(reader)
    cmd.append(select(r.s,reader,request,a.out,n*10+j))
   row=dict(round=n,start=start,commands=cmd,observed=[]);rep['rounds'].append(row)
   last=None
   for j in range(1000):
    if reader.scene()!=510:raise RuntimeError('battle exited early')
    q=observe();sig=(q['unit'],q['ability'],q['command'],q['memory'],q['pp'],q['hp'],q['seal'])
    if sig!=last and q['unit']==128 and q['ability']:
     row['observed'].append(q);r.shot(f'round-{n:02}-enemy-{len(row["observed"]):02}-a{q["ability"]}')
    last=sig
    if menu(reader)['phase']=='party':
     r.s.run(24)
     if menu(reader)['phase']=='party':break
    tap(r.s,'A',.08)
   else:raise RuntimeError('round budget exhausted')
   row['end']=observe();row['party']=read_battle_snapshot(r.g,r.sym)['party'];r.write_report();print(n,start['hp'],start['pp'],[(x['ability'],x['memory'],x['pp']) for x in row['observed']],row['end'],flush=True)
  rep['ok']=True
 except Exception as e:
  import traceback
  rep['error']=repr(e);rep['traceback']=traceback.format_exc();print(rep['traceback'],flush=True)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';r.write_report()
 return not rep['ok']
if __name__=='__main__':raise SystemExit(main())
