"""Read-only targeted trace; no memory writes after seeded fixture boot."""
import json, os, struct, sys, hashlib
from pathlib import Path
from ashfall_runner import Run, Fail
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor, guard_round
p=Path(sys.argv[1]); rom=Path(sys.argv[2]); elf=Path(sys.argv[3]); base=Path(sys.argv[4]);out=p/'targeted-low-pp'
sc=json.load(open(p/'endurance.json'));sc['steps']=sc['steps'][:9];sc['name']='R496 targeted low-PP cadence';
r=Run(sc,rom,elf,'.',out,base,'headless');r.s=None
r.rep.update(status='running',fixture='synthetic level55 seven Djinn; guard only; read-only bus sampling',actions=[],guard_rounds=[]);r.write_report()
try:
 r.make_save();r.start_session(r.save);r.boot()
 for i,s in enumerate(sc['steps']):r.step(i,s)
 b=read_battle_snapshot(r.g,r.sym)
 assert b['formation']==393 and [e['enemy_id'] for e in b['enemies']]==[177]
 r.rep['initial_battle']=b;start=r.s.frames; last=None; stable=0; observed=[]
 for i in range(5000):
  b=read_battle_snapshot(r.g,r.sym)
  if not b['active']:raise Fail('battle closed before fallback observed')
  if menu_actor(r)==-1:
   idx=len(r.rep['guard_rounds'])+1
   r.rep['guard_rounds'].append(guard_round(r,idx,[u['unit'] for u in b['party'] if u['hp']>0]));r.write_report()
  r.s._cmd('keys '+str(1 if i%3==0 else 0));r.s.run(12)
  b=read_battle_snapshot(r.g,r.sym)
  if not b['active']:continue
  w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0]
  t=r.g.read(w+0x654,0x64);u=t[0];a=struct.unpack_from('<I',t,0x4c)[0]; targets=list(t[2:2+min(t[1],7)])
  ep=struct.unpack('<I',r.g.read(r.sym['gEnemyUnits'],4))[0]; slot=(struct.unpack('<I',r.g.read(ep+0x120,4))[0]>>1)&7
  pp=b['enemies'][0]['pp'];sig=(u,a,slot,tuple(targets))
  stable=stable+1 if sig==last else 0;last=sig
  if u==128 and a and stable==2:
   rec=dict(frame=r.s.frames-start,ability=a,nextslot=slot,pp=pp,targets=targets,round=len(r.rep['guard_rounds']),phase=b['playback_phase'])
   if not r.rep['actions'] or (a,slot,rec['round'])!=(r.rep['actions'][-1]['ability'],r.rep['actions'][-1]['nextslot'],r.rep['actions'][-1]['round']):
    r.rep['actions'].append(rec)
    if slot==4 and a==1 and pp<30:
     rec['shot']=r.shot(f'low-pp-{rec["frame"]}-attack-next4');observed.append(rec)
    elif observed and slot==5 and a in (176,1):
     rec['shot']=r.shot(f'after-fallback-{rec["frame"]}-next5');r.rep['observed']=[observed[-1],rec];break
  if i%100==0:r.write_report()
 else:raise Fail('no stable low-PP fallback and following slot within budget')
 r.rep.update(ok=True,status='passed')
except Exception as e:r.rep.update(ok=False,status='failed',error=repr(e))
finally:
 if r.s:r.s._cmd('keys 0');r.s.stop()
 r.write_report()
print(json.dumps({k:r.rep.get(k) for k in ('ok','error','observed')}))
raise SystemExit(0 if r.rep.get('ok') else 1)
