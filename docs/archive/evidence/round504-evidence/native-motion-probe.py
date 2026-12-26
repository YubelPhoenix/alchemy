import json,struct
from pathlib import Path
from ashfall_runner import Run
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor,guard_round
sc=json.load(open('/tmp/r504-scenario.json'));out=Path('/tmp/r504-motion');r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','.',out,'/tmp/r501party.sav','headless');r.s=None
report={'ok':False,'actions':[],'samples':[],'guard_rounds':[]}; last=None
try:
 r.make_save();r.start_session(r.save);r.boot()
 for i,s in enumerate(sc['steps']):r.step(i,s)
 initial=read_battle_snapshot(r.g,r.sym);assert initial['formation']==394;start=r.s.frames
 for i in range(500):
  b=read_battle_snapshot(r.g,r.sym)
  if not b['active']:break
  if menu_actor(r)==-1 and len(report['guard_rounds'])<2:
   report['guard_rounds'].append(guard_round(r,len(report['guard_rounds'])+1,[u['unit'] for u in b['party'] if u['hp']>0]))
  r.s._cmd('keys '+str(1 if i%4==0 else 0));r.s.run(6)
  b=read_battle_snapshot(r.g,r.sym)
  if not b['active']:break
  w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];t=r.g.read(w+0x654,0x64);u=t[0];a=struct.unpack_from('<I',t,0x4c)[0];sig=(u,a,b['playback_phase'])
  if u==128 and a:
   if sig!=last:report['actions'].append({'frame':r.s.frames-start,'ability':a,'phase':b['playback_phase']})
   if i%5==0: report['samples'].append({'frame':r.s.frames-start,'ability':a,'shot':r.shot(f'kegare-motion-{i:03d}')})
  last=sig
  if len(report['guard_rounds'])==2 and len({x['ability'] for x in report['actions']})>=2 and len(report['samples'])>=15:break
 report['ok']=bool(report['samples'] and report['actions']);report['final_battle']=read_battle_snapshot(r.g,r.sym)
except Exception as e:report['error']=repr(e)
finally:
 if r.s:r.s._cmd('keys 0');r.s.stop()
 (out/'motion-report.json').write_text(json.dumps(report,indent=2));r.write_report();print(json.dumps({k:report.get(k) for k in ('ok','error','actions')}))
