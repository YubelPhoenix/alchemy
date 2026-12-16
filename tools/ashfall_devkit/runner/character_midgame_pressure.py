"""Bounded native defense probe of both existing campaign character fights.
Use manifest-pinned midgame fixture, heal HP/PP gauges offline only, never
boost levels, attributes, equipment or Djinn. No release balance claim.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from ashfall_runner import Run,Fail
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor,guard_round
import save_patch as sp
HERE=Path(__file__).resolve().parent

def trace(rom,elf,base,out,case):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 sav=sp.Sav(Path(base).read_bytes());buf=sav.buffer(0)
 for i in range(4):
  u=sp.SAVEBLOCK_OFF+0x2c0+i*0x14c
  hp,pp=struct.unpack_from('<hh',buf,u+0x34)
  struct.pack_into('<hh',buf,u+0x14,0x4000,0x4000)
  struct.pack_into('<hh',buf,u+0x38,hp,pp)
 sav.store(0,buf);fixture=out/'healed-midgame.sav';fixture.write_bytes(sav.d)
 sc=json.loads((HERE/'scenarios'/('pass392/heart-suhalla-entry.json' if case=='heart' else 'pass457-kegare-challenge-accept.json')).read_text());sc['name']=case+' healed midgame guard pressure';sc['steps']=[s for s in sc['steps'] if 'checkpoint' not in s and 'battle_checkpoint' not in s]
 r=Run(sc,rom,elf,'.',out,fixture,'headless');r.s=None
 r.rep.update(status='running',fixture_scope='diagnostic location and flag setup; level 21/21/21/26 fixture, HP/PP restored only, no stat or gear boosts; guard-only pressure, not optimized or late-game balance',source_save_sha256=hashlib.sha256(Path(base).read_bytes()).hexdigest(),fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),rounds=[]);r.write_report()
 try:
  r.make_save();r.start_session(r.save);r.boot()
  for i,s in enumerate(sc['steps']):r.step(i,s)
  b=read_battle_snapshot(r.g,r.sym)
  assert b['formation']==(393 if case=='heart' else 394)
  r.rep['initial_battle']=b;r.shot('battle-entry')
  # Advance battle text only until command menu, then commit a true native
  # defend round for each eligible surviving party member.
  for roundnum in (1,2):
   for _ in range(160):
    b=read_battle_snapshot(r.g,r.sym)
    if not b['active']:raise Fail('battle closed before guarded round')
    if menu_actor(r)==-1:break
    r.s.press('A',wait=.2,hold=.06)
   else:raise Fail('party menu not reached')
   before=read_battle_snapshot(r.g,r.sym)
   commands=guard_round(r,roundnum,[u['unit'] for u in before['party'] if u['hp']>0]);r.s.run(60)
   for _ in range(400):
    b=read_battle_snapshot(r.g,r.sym)
    if not b['active'] or menu_actor(r)==-1:break
    r.s.press('A',wait=.15,hold=.06)
   else:raise Fail('guard round did not resolve')
   if not b['active']:raise Fail('battle closed before round readback')
   r.rep['rounds'].append(dict(round=roundnum,commands=commands,before=before,after=b,shot=r.shot(f'after-round-{roundnum}')));r.write_report()
  r.rep.update(status='passed',ok=True)
 except Exception as e:
  r.rep.update(status='failed',ok=False,error=repr(e))
  if r.s:r.shot('failure-final')
 finally:
  if r.s:r.s._cmd('keys 0');r.s.stop()
  r.write_report()
 return r.rep
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
 p.add_argument('--case',choices=['heart','kegare'],required=True);a=p.parse_args();r=trace(a.rom,a.elf,a.base_save,a.out,a.case);print(json.dumps({k:r.get(k) for k in ('status','error','rounds')}));raise SystemExit(0 if r['ok'] else 1)
