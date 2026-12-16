import json,struct,hashlib,sys
from pathlib import Path
from ashfall_runner import Run
from battle_controller import BattleReader
from tactical_probe import menu,actions,tap,select,fight
from battleforge import summon_state
import save_patch as sp
out=Path('/tmp/r502-rush');out.mkdir(exist_ok=False)
sav=sp.Sav(Path('/tmp/r501party.sav').read_bytes());b=sav.buffer(0);sb=sp.SAVEBLOCK_OFF
for unit,e in enumerate((0,2,3,1)):
 u=sb+0x2c0+unit*0x14c;struct.pack_into('<I',b,u+0x108+4*e,0);b[u+0x11c+e]=0
 for j in range(3):struct.pack_into('<BBBb',b,sb+20+4*(3*unit+j),e,j,unit,-1)
struct.pack_into('<i',b,sb+276,12);sav.store(0,b);seed=out/'seed.sav';seed.write_bytes(sav.d)
sc=json.load(open('/tmp/r501fight.json'));sc['name']='R502 prepared three-Djinn summon opening';sc['steps']=sc['steps'][:9]
r=Run(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','.',out,seed,'headless');r.s=None
report={'fixture':'Synthetic R501 level 19; all 12 held Djinn pre-positioned on standby offline; not natural acquisition','queued':[],'samples':[],'ok':False,'fixture_sha256':hashlib.sha256(seed.read_bytes()).hexdigest()}
def record(label):
 snap=reader.snapshot(); raw=r.g.read(r.sym['gSaveBlock']+20,260); rec=[dict(element=e,index=i,unit=u,turns=t) for e,i,u,t in struct.iter_unpack('<BBBb',raw[:4*struct.unpack_from('<i',raw,256)[0]])]; row=dict(label=label,frame=r.s.frames,battle=snap,recovery=rec,menu=menu(reader),actions=actions(reader));report['samples'].append(row);return row
try:
 r.make_save();r.start_session(r.save);r.boot()
 for i,s in enumerate(sc['steps']):r.step(i,s)
 reader=BattleReader(r.g,r.sym)
 for i in range(120):
  if menu(reader)['phase']=='party':break
  tap(r.s,'A',.15)
 else:raise RuntimeError('party row not reached')
 first=record('initial');assert first['battle']['formation']==420;assert len(first['recovery'])==12 and all(x['turns']==-1 for x in first['recovery']);r.shot('initial')
 mask=int.from_bytes(r.g.read(r.sym['gSaveBlock']+12,4),'little');standby=[3]*4;report['mask']=mask
 tap(r.s,'A',.5)
 for i in range(4):
  m=menu(reader);assert m['phase']=='member',m;actor=m['actor'];sid={0:8,1:10,2:11,3:9}[actor];order=summon_state.menu_order(mask,standby);idx=order.index(sid)
  for _ in range(3):tap(r.s,'RIGHT',.2)
  tap(r.s,'A',.5)
  for _ in range(idx):tap(r.s,'DOWN',.18)
  r.shot(f'summon-{actor}-list');tap(r.s,'A',.5)
  for j in range(6):
   row=record('queue-check');q=[x for x in row['actions'] if x['unit']==actor and x['kind']==6 and x['parameter']==sid]
   if q:break
   assert row['menu']['actor']==actor,row['menu'];tap(r.s,'A',.3)
  else:raise RuntimeError(f'summon {sid} not queued')
  report['queued'].append({'unit':actor,'summon':sid,'native_action':q[0],'menu_order':order});standby=[a-b for a,b in zip(standby,summon_state.definitions()[sid][1])];r.shot(f'summon-{actor}-queued')
 for i in range(2400):
  if reader.scene()!=510:break
  if i%10==0:
   row=record('playback')
   if row['menu']['phase']=='party':break
   if i%60==0:r.shot(f'playback-{i:04}')
  if i%12==0:r.s.press('A',wait=0,hold=1/60)
  else:r.s.run(1)
 report['opening_end']=record('opening_end');r.shot('opening-end');report['ok']=len(report['queued'])==4 and report['opening_end']['menu']['phase']=='party';report['result']=report['opening_end']['battle']
except Exception as e:
 report['error']=repr(e)
 if r.s:r.shot('failure')
finally:
 if r.s:r.s.stop()
 (out/'rush-report.json').write_text(json.dumps(report,indent=2));r.write_report();print(json.dumps({k:report.get(k) for k in ('ok','error','queued','result')}))
