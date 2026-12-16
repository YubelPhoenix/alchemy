#!/usr/bin/env python3
"""Read-only targeted chief pressure diagnostic; no live memory writes.
Only one member exposed and wounded; other three defend through native menus.
Separate from the unmodified four-party victory regression, no balance claim.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from ashfall_runner import Run,Fail
from battle_readback import read_battle_snapshot
from aja_combat_trace import menu_actor
import save_patch as sp
HERE=Path(__file__).resolve().parent

def trace(rom,elf,base,out,exposed):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 sav=sp.Sav(Path(base).read_bytes());buf=sav.buffer(0)
 for i in range(4):
  u=sp.SAVEBLOCK_OFF+0x2c0+i*0x14c
  hp,pp=struct.unpack_from('<hh',buf,u+0x34)
  gauge=0x1ccc if i in (0,3) else 0x4000
  struct.pack_into('<hh',buf,u+0x14,gauge,0x4000)
  struct.pack_into('<hh',buf,u+0x38,hp*gauge//0x4000,pp)
 sav.store(0,buf);fixture=out/'wounded-party.sav';fixture.write_bytes(sav.d)
 sc=json.loads((HERE/'scenarios/pass457/altin-relief-inquiry-victory.json').read_text());sc['name']=f'Altin chief pressure, exposed party member {exposed}';sc['steps']=sc['steps'][:next(i for i,s in enumerate(sc['steps']) if 'battle_checkpoint' in s)]
 r=Run(sc,rom,elf,'.',out,fixture,'headless');r.s=None
 r.rep.update(status='running',fixture_scope='seeded midgame party, offline HP gauges Isaac and Mia 45%, other two healthy; unchanged level/gear/stats; native controller commands',source_save_sha256=hashlib.sha256(Path(base).read_bytes()).hexdigest(),fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),trace_tool_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),actions=[],rounds=[]);r.write_report()
 def read_unit(u):return r.g.read(r.sym['gSaveBlock']+0x2c0+0x14c*u,0x14c)
 try:
  r.make_save();r.start_session(r.save);r.boot()
  for i,s in enumerate(sc['steps']):r.step(i,s)
  b=read_battle_snapshot(r.g,r.sym);assert b['formation']==411 and [e['enemy_id'] for e in b['enemies']]==[187,187,188]
  assert all((u['hp']*2<=u['hp_max'])==(u['unit'] in (0,3)) for u in b['party']),b
  r.rep['initial_battle']=b;last=None
  for i in range(1000):
   b=read_battle_snapshot(r.g,r.sym)
   if not b['active']:raise Fail('battle closed before coordinated chief strike')
   if menu_actor(r)==-1 and len(r.rep['rounds'])<3:
    r.s._cmd('keys 0');r.s.run(24);eligible=[]
    for u in b['party']:
     if u['hp']<=0:continue
     data=read_unit(u['unit']);status=list(data[0x139:0x13d]);n=data[0x43]
     if not any(status):eligible.extend([u['unit']]*n)
    if exposed not in eligible:raise Fail('exposed member unable to act')
    r.s.press('A',wait=.35,hold=.06);records=[]
    for u in eligible:
     if menu_actor(r)!=u:raise Fail(f'expected {u}, got {menu_actor(r)}')
     if u==exposed:
      r.s.press('A',wait=.25,hold=.06);r.s.press('A',wait=.25,hold=.06);cmd=0
     else:
      r.s.press('LEFT',wait=.15,hold=.06);r.s.press('A',wait=.25,hold=.06);cmd=3
     w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];data=r.g.read(w+0x2ec,20*16)
     actions=[struct.unpack_from('<8h',data,j*16) for j in range(20)]
     if not any(a[0]==u and a[3]==cmd for a in actions):raise Fail(f'command not confirmed for {u}: {actions[:8]}')
     records.append({'member':u,'command':cmd})
    r.rep['rounds'].append(records);r.write_report()
   r.s._cmd('keys '+str(1 if i%4==0 else 0));r.s.run(6)
   b=read_battle_snapshot(r.g,r.sym)
   if not b['active']:continue
   w=struct.unpack('<I',r.g.read(r.sym['gBattleWork'],4))[0];t=r.g.read(w+0x654,0x64);u=t[0];a=struct.unpack_from('<I',t,0x4c)[0];targets=list(t[2:2+min(t[1],7)])
   sig=(u,a,tuple(targets),b['playback_phase'])
   if u==130 and a and sig!=last and b['playback_phase']==10:
    guards={str(p['unit']):read_unit(p['unit'])[0x12b] for p in b['party']}
    ep=struct.unpack('<I',r.g.read(r.sym['gEnemyUnits'],4))[0];crew=[e for e in b['enemies'] if e['enemy_id']==187 and e['hp']>0 and not any(r.g.read(ep+0x14c*(e['unit']-128)+0x13b,2))]
    rec=dict(frame=r.s.frames,unit=u,ability=a,targets=targets,phase=b['playback_phase'],party=b['party'],enemies=b['enemies'],guards=guards,active_crew=[e['unit'] for e in crew]);r.rep['actions'].append(rec)
    member=next(p for p in b['party'] if p['unit']==exposed)
    if a in (1,452) and targets==[exposed] and crew and 0<member['hp']*2<=member['hp_max'] and guards[str(exposed)]==0 and all(guards[str(p['unit'])] for p in b['party'] if p['unit']!=exposed and p['hp']>0):
     rec['shot']=r.shot(f'chief-ability-{a}-target-{exposed}');r.rep['observed']=rec;break
   last=sig
   if i%60==0:r.write_report()
  if 'observed' not in r.rep:raise Fail('no live chief strike with confirmed coordination and guards')
  r.rep.update(ok=True,status='passed')
 except Exception as e:r.rep.update(ok=False,status='failed',error=repr(e))
 finally:
  if r.s:r.s._cmd('keys 0');r.s.stop()
  r.write_report()
 return r.rep
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
 p.add_argument('--exposed',type=int,choices=(0,3),required=True);a=p.parse_args();r=trace(a.rom,a.elf,a.base_save,a.out,a.exposed);print(json.dumps({k:r.get(k) for k in ('status','error','observed')}));raise SystemExit(0 if r['ok'] else 1)
