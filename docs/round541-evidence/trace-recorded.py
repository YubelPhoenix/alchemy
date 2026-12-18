import json,struct,sys
from pathlib import Path
from ashfall_runner import Run
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor,guard_round
root=Path('/mnt/data/alchemy'); rom,elf,base,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=False)
sc=json.loads((root/'tools/ashfall_devkit/runner/scenarios/pass392/heart-suhalla-entry.json').read_text());sc['steps']=[s for s in sc['steps'] if 'checkpoint' not in s and 'battle_checkpoint' not in s]
r=Run(sc,rom,elf,'.',out,base,'headless');r.s=None
res={'scope':'synthetic level 30 four-Djinn party, actual controller Defend commands, read-only after boot','actions':[],'rounds':[],'frames':[],'ok':False}
try:
 r.make_save();r.start_session(r.save)
 raw_timeline=[];raw_cmd=r.s._cmd
 def tracked_cmd(line):
  if line.startswith('keys '):raw_timeline.append([r.s.frames,int(line.split()[1])])
  return raw_cmd(line)
 r.s._cmd=tracked_cmd
 r.boot()
 for i,s in enumerate(sc['steps']):r.step(i,s)
 b=read_battle_snapshot(r.g,r.sym);assert b['formation']==393 and len(b['party'])==4,b
 res['initial']=b;last=None;last_shot=-100;casts=0;round_no=0
 for i in range(3000):
  b=read_battle_snapshot(r.g,r.sym)
  if not b['active']:break
  if menu_actor(r)==-1 and round_no<6:
   round_no+=1;res['rounds'].append(guard_round(r,round_no,[u['unit'] for u in b['party'] if u['hp']>0]))
  r.s._keys(1 if i%4==0 else 0);r.s.run(6)
  b=read_battle_snapshot(r.g,r.sym)
  if not b['active']:break
  work=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];t=r.g.read(work+0x654,0x64);u=t[0];a=struct.unpack_from('<I',t,0x4c)[0];targets=list(t[2:2+min(t[1],7)])
  ep=struct.unpack('<I',r.g.read(r.sym['gEnemyUnits'],4))[0];nextslot=(struct.unpack('<I',r.g.read(ep+0x120,4))[0]>>1)&7
  stages={str(p['unit']):struct.unpack('<b',r.g.read(r.sym['gSaveBlock']+0x2c0+0x14c*p['unit']+0x133,1))[0] for p in b['party']}
  sig=(u,a,tuple(targets),nextslot)
  if u==128 and a and sig!=last:
   record=dict(frame=r.s.frames,ability=a,targets=targets,nextslot=nextslot,attack_stages=stages,party=b['party']);res['actions'].append(record)
   if a==488 and nextslot==1 and len(targets)==1:
    r.s.run(12);t2=r.g.read(work+0x654,0x64)
    if (t2[0],struct.unpack_from('<I',t2,0x4c)[0],list(t2[2:2+min(t2[1],7)]))==(u,a,targets):
     casts+=1;record['confirmed']=True;record['shot']=str(r.shot(f'heartrender-{casts}-{r.s.frames}'))
  last=sig
  if r.s.frames-last_shot>=24:
   p=out/f'frame-{r.s.frames:06}.png';r.s.frame(p);res['frames'].append([r.s.frames,p.name]);last_shot=r.s.frames
  if casts>=2:
   r.s.run(80);p=out/f'frame-{r.s.frames:06}.png';r.s.frame(p);res['frames'].append([r.s.frames,p.name]);res['final']=read_battle_snapshot(r.g,r.sym);res['final_stages']={str(p['unit']):struct.unpack('<b',r.g.read(r.sym['gSaveBlock']+0x2c0+0x14c*p['unit']+0x133,1))[0] for p in res['final']['party']};res['ok']=True;break
except Exception as e:res['error']=repr(e)
finally:
 if r.s:res['timeline']=raw_timeline;r.s._keys(0);r.s.stop()
 (out/'trace.json').write_text(json.dumps(res,indent=2));print(json.dumps({'ok':res['ok'],'error':res.get('error'),'casts':[(x['frame'],x['targets'],x['attack_stages']) for x in res['actions'] if x.get('confirmed')],'rounds':len(res['rounds'])}))
