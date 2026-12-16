#!/usr/bin/env python3
"""Ordinary controller Cure Poison diagnostic on copied save; no live writes."""
import argparse,json,struct,hashlib
from pathlib import Path
from ashfall_runner import Run
from battle_controller import BattleReader
from tactical_probe import menu,actions,tap,select
from lighting_clock_trace import TAG,phase,elapsed
from reward_seed import ORIGINAL
import save_patch as sp
import status_hit, djinn_state

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('rom','elf','base','out'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--poison',type=int,choices=(0,1,2),required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 raw=a.base.read_bytes();assert hashlib.sha256(raw).hexdigest()==ORIGINAL
 sav=sp.Sav(raw);b=sav.buffer(0);sb=sp.SAVEBLOCK_OFF;u=sb+0x2c0
 struct.pack_into('<I',b,sb+8,TAG|71200);b[sb+0x1f8:sb+0x200]=bytes([0,1,2,3,255,255,255,255]);b[u+0x131]=a.poison
 for i in range(4):sp.flag_put(b,i,1)
 sav.store(0,b);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc=json.loads((Path(__file__).parent/'scenarios/pass457/blackmere-first-visit-theft.json').read_text());sc['name']=f'r465-cure-poison-{a.poison}';sc['steps']=[];sc['start']['flags']+=['0x3','0x873'];sc['start']['clear']+=['0x160','0x161','0x162','0x163','0x15f']
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rep['ok']=False;rows=[]
 try:
  r.make_save();r.start_session(r.save);r.boot();reader=BattleReader(r.g,r.sym)
  for i in range(120):
   if reader.scene()==510:break
   assert reader.scene()==r.scene_id('SceneId_WorldMap');r.s.press('DOWN' if i%2==0 else 'UP',hold=.45,wait=.10)
  assert reader.scene()==510
  def observe(label):
   addr=r.sym['gSaveBlock'];raw=r.g.read(addr+0x2c0,0x14c);mia=r.g.read(addr+0x2c0+3*0x14c,0x14c);m=menu(reader)
   row=dict(label=label,frame=r.s.frames,engine=int.from_bytes(r.g.read(r.sym['gPlayTimeFrames'],4),'little'),phase=phase(int.from_bytes(r.g.read(addr+8,4),'little')),menu=m['phase'],actor=m['actor'],poison=raw[0x131],hp=struct.unpack_from('<h',raw,0x38)[0],mia_pp=struct.unpack_from('<h',mia,0x3a)[0],seed=int.from_bytes(r.g.read(r.sym['gBattleRandomSeed'],4),'little'),actions=actions(reader));row['target_state']=dict(hp=row['hp'],luck=raw[0x42],poison=raw[0x131],delusion=raw[0x138],confusion=raw[0x139],charm=raw[0x13a],stun=raw[0x13b],sleep=raw[0x13c],psySeal=raw[0x13d],haunt=raw[0x140],grimReaper=raw[0x141]);rows.append(row);return row
  for i in range(600):
   if menu(reader)['phase']=='party':break
   tap(r.s,'A',.15)
  else:raise AssertionError('party menu not reached')
  start=observe('party');r.shot('party');assert start['poison']==a.poison,start
  tap(r.s,'A',.5)
  for actor in range(3):
   assert menu(reader)['actor']==actor;select(r.s,reader,'defend',a.out,actor)
  assert menu(reader)['actor']==3
  tap(r.s,'RIGHT');tap(r.s,'A',.65);m=menu(reader);assert m['phase']=='submenu' and m['actor']==3,m
  abilities=djinn_state.top_rows(djinn_state.ABILITIES);candidate=[i for i,x in enumerate(abilities) if '.effect = ABILITY_EFFECT_CURE_POISON' in x and '.ppCost = 2,' in x];assert len(candidate)==1,candidate;aid=candidate[0];assert aid in m['abilities'],(aid,m)
  for _ in range(m['abilities'].index(aid)):tap(r.s,'DOWN',.15)
  r.shot('cure-list');tap(r.s,'A',.5)
  if not a.poison:
   for _ in range(3):tap(r.s,'LEFT',.15)
  r.shot('target');observe('target')
  for i in range(5):
   q=observe('confirm');found=[x for x in q['actions'] if x['unit']==3 and x['kind']==1 and x['parameter']==aid]
   if found:break
   assert q['actor']==3,q;tap(r.s,'A',.35)
  else:raise AssertionError('cure command not queued')
  assert len(found)==1 and found[0]['target']==0x100,found
  rep['queued']=found[0];r.shot('queued');before=q;last=None
  for i in range(3600):
   assert reader.scene()==510
   q=observe('playback')
   if i%12==0 or last is not None and (q['poison'],q['mia_pp'])!=(last['poison'],last['mia_pp']):r.shot(f'playback-{i:04}')
   if q['menu']=='party' and i>10:break
   last=q
   if i%12==0:r.s.press('A',wait=0,hold=1/60)
   else:r.s.run(1)
  else:raise AssertionError('next turn not reached')
  r.shot('end');rep['before']=start;rep['after']=q
  changes=[(x,y) for x,y in zip(rows,rows[1:]) if x['seed']!=y['seed'] or x['poison']!=y['poison']]
  if a.poison:
   assert len(changes)==1,changes
   pre,post=changes[0];assert post['frame']==pre['frame']+1 and pre['poison']==a.poison and post['poison']==0,(pre,post)
  else:
   assert not changes,changes;pre=before;post=q
  # Cure Poison has a fixed base rate; elemental levels and weakness slots
  # are irrelevant to this branch, not inferred from the native units.
  contract=dict(schema=1,mode='ordinary_effect_roll',effect='CURE_POISON',distance=0,caster_level=0,target_level=0,weak_effects=['NONE']*4,target=pre['target_state'],seed=pre['seed'])
  model=status_hit.review(contract);(a.out/'contract.json').write_text(json.dumps(contract,indent=2));rep['model']=model;assert model['hit']==bool(a.poison)
  assert model['seed_after']==post['seed'],(model,post)
  rep['native_seed_boundary']=dict(before_frame=pre['frame'],after_frame=post['frame'],before=pre['seed'],after=post['seed'],observed_rng_steps=model['rng_calls'],fixed_rate_irrelevant_inputs=['caster_level','target_level','weak_effects'])
  assert q['poison']==0 and q['mia_pp']==start['mia_pp']-2,(start,q)
  rep['frames']=q['frame']-start['frame'];rep['engine_frames']=q['engine']-start['engine'];rep['clock_ticks']=elapsed(start['phase'],q['phase']);assert rep['clock_ticks']==rep['frames'];rep['ok']=True
 except Exception as e:
  import traceback
  rep['error']=repr(e);rep['traceback']=traceback.format_exc()
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';r.write_report();(a.out/'trace.json').write_text(json.dumps(rows,indent=2))
 print(json.dumps({k:rep.get(k) for k in ('ok','error','queued','frames','engine_frames','clock_ticks')}));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
