"""Native diagnostic, matched fixture, real button inputs and read-only state."""
import argparse, json, os, struct, sys, hashlib
from pathlib import Path
R=Path('/mnt/data/ashfall'); HERE=R/'tools/ashfall_devkit/runner';sys.path.insert(0,str(HERE))
from ashfall_runner import Run,Fail
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor,guard_round
from battle_controller import BattleReader
from tactical_probe import select,menu,tap
import save_patch as sp
p=argparse.ArgumentParser();p.add_argument('mode',choices=['baseline','candidate']);p.add_argument('--out',required=True);p.add_argument('--profile',action='store_true');p.add_argument('--attackers',default='');a=p.parse_args();attackers={int(i) for i in a.attackers.split(',') if i}
out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
base=Path('/mnt/data/recovery/build-kit/qa/pass247/original.sav');sav=sp.Sav(base.read_bytes());buf=sav.buffer(0)
# The recovery base is a one-member prologue save; explicitly seed the
# initialized adult four-member roster before boot.
for i in range(8):sp.flag_put(buf,i,i<4)
buf[sp.SAVEBLOCK_OFF+0x1f8:sp.SAVEBLOCK_OFF+0x200]=bytes(range(8))
sp.flag_put(buf,0x20,0)
# Isolate AI over several rounds; do not claim representative balance.
for i in range(4):
 u=sp.SAVEBLOCK_OFF+0x2c0+i*0x14c
 for offset,value in [(0x10,1500),(0x34,1500),(0x38,1500),(0x1a,700),(0x3e,700),(0x14,0x4000),(0x16,0x4000),(0x12,250),(0x36,250),(0x3a,250)]:struct.pack_into('<H',buf,u+offset,value)
sav.store(0,buf);fixture=out/'fixture.sav';fixture.write_bytes(Path('/mnt/data/r554/level35-fixture.sav').read_bytes() if a.profile else sav.d)
romdir=Path('/mnt/data/r554/baseline') if a.mode=='baseline' else R/'out/tbs-en'
sc=json.loads((HERE/'scenarios/pass457-kegare-challenge-accept.json').read_text());sc['name']='Lalivero Kegare late-cycle Bind '+a.mode;sc['start']['xz']=[392,328];sc['steps']=[s for s in sc['steps'] if not ('expect' in s and s['expect'].get('flags',{}).get('0xa0f')==1)]
r=Run(sc,romdir/'tbs-en.gba',romdir/'tbs-en.elf','.',out,fixture,'headless');r.s=None;r.rep.update(status='running',fixture_scope='synthetic level 35, five Set Djinn per member and native-table gear; no natural acquisition claim' if a.profile else 'synthetic boosted HP/DEF/PP; no balance claim',fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),actions=[],guard_rounds=[]);r.write_report()
try:
 r.make_save();r.start_session(r.save);r.boot()
 for i,s in enumerate(sc['steps']):r.step(i,s)
 b=read_battle_snapshot(r.g,r.sym);assert b['formation']==394 and [x['enemy_id'] for x in b['enemies']]==[178],b
 assert any(x['unit']==3 and x['hp']>0 for x in b['party']),b
 r.rep['initial_battle']=b;start=r.s.frames;last=None;rounds=0;reader=BattleReader(r.g,r.sym)
 for i in range(3000):
  b=read_battle_snapshot(r.g,r.sym)
  if not b['active']:raise Fail('battle closed before late slot evidence')
  if menu_actor(r)==-1 and rounds<8:
   rounds+=1
   if attackers:
    r.s._cmd('keys 0');r.s.run(24);tap(r.s,'A',.45);records=[]
    for _ in range(10):
     m=menu(reader)
     if m['phase']!='member':break
     u=m['actor'];records.append(select(r.s,reader,'attack' if u in attackers else 'defend',out,rounds*10+len(records)))
    if not records:raise Fail('no mixed commands')
    r.rep['guard_rounds'].append({'commands':records,'attackers':sorted(attackers)})
   else:r.rep['guard_rounds'].append(guard_round(r,rounds,[u['unit'] for u in b['party'] if u['hp']>0]))
   r.write_report()
  r.s._cmd('keys '+str(1 if i%4==0 else 0));r.s.run(6)
  b=read_battle_snapshot(r.g,r.sym)
  if not b['active']:continue
  w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];t=r.g.read(w+0x654,0x64);u=t[0];ability=struct.unpack_from('<I',t,0x4c)[0];targets=list(t[2:2+min(t[1],7)])
  ep=struct.unpack('<I',r.g.read(r.sym['gEnemyUnits'],4))[0];nextslot=(struct.unpack('<I',r.g.read(ep+0x120,4))[0]>>1)&7
  seal=r.g.read(r.sym['gSaveBlock']+0x2c0+3*0x14c+0x13d,1)[0];mia=next(x for x in b['party'] if x['unit']==3)
  sig=(u,ability,tuple(targets),nextslot)
  if u==128 and ability and sig!=last:
   # The first sampling point can still be between staging and animation.
   # Confirm the complete action signature across three further frames.
   r.s.run(3);t2=r.g.read(w+0x654,0x64);slot2=(struct.unpack('<I',r.g.read(ep+0x120,4))[0]>>1)&7
   if (t2[0],struct.unpack_from('<I',t2,0x4c)[0],tuple(t2[2:2+min(t2[1],7)]),slot2)!=sig:
    last=sig;continue
   rec=dict(frame=r.s.frames-start,round=rounds,ability=ability,targets=targets,nextslot=nextslot,mia_seal=seal,mia_hp=mia['hp'],mia_pp=mia['pp']);rec['shot']=r.shot(f'kegare-{rec["frame"]}-{ability}-slot-{nextslot}');r.rep['actions'].append(rec);r.write_report()
   if nextslot==7 and (a.profile and ability in (31,121) or seal==0 and mia['hp']>0 and mia['pp']>0 and ability==(31 if a.mode=='baseline' else 121) and (a.mode=='baseline' or targets==[3])):
    r.rep['observed']=rec
    # Capture actual animation frames and post-action status with ordinary inputs.
    frames=out/'film';frames.mkdir();r.rep['film']=[]
    start_film=r.s.frames
    for n in range(90):
     current=read_battle_snapshot(r.g,r.sym)
     if not current['active']:break
     t3=r.g.read(w+0x654,0x64);a3=struct.unpack_from('<I',t3,0x4c)[0]
     if n>3 and (t3[0]!=128 or a3!=ability):break
     f=r.s.frames-start;frame_path=frames/f'{f:05}.png';r.s.frame(frame_path)
     m=next(x for x in current['party'] if x['unit']==3)
     seal3=r.g.read(r.sym['gSaveBlock']+0x2c0+3*0x14c+0x13d,1)[0]
     r.rep['film'].append(dict(frame=f,shot=str(frame_path.relative_to(out)),mia_seal=seal3,mia_hp=m['hp'],mia_pp=m['pp']))
     r.s._cmd('keys '+str(1 if n%4==0 else 0));r.s.run(6)
    r.rep['post_action']=r.rep['film'][-1];r.rep.update(ok=True,status='passed');break
  last=sig
  if rounds>=8 and menu_actor(r)==-1:raise Fail('eight round limit')
 else:raise Fail('frame limit')
except Exception as e:r.rep.update(ok=False,status='failed',error=repr(e))
finally:
 if r.s:r.s._cmd('keys 0');r.s.stop()
 r.write_report()
print(json.dumps({k:r.rep.get(k) for k in ('status','error','observed','actions')}));sys.exit(0 if r.rep['ok'] else 1)
