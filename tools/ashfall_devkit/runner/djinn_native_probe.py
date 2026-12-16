#!/usr/bin/env python3
"""Controller-driven ordinary Djinn unleash/re-set; read-only native observations."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from battle_controller import BattleReader
from tactical_probe import menu,actions,tap,select
def recovery(raw):
 if len(raw)!=260:raise ValueError("recovery table size")
 count=struct.unpack_from("<i",raw,256)[0]
 if not 0<=count<=64:raise ValueError("recovery count")
 return [dict(element=e,index=i,unit=u,turns=t) for e,i,u,t in struct.iter_unpack("<BBBb",raw[:count*4])]
import djinn_state
from lighting_clock_trace import TAG,phase,elapsed
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ('rom','elf','base','out'):p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--case',choices=['unleash','set','blight-set','blight-unleash'],required=True);p.add_argument('--pre-command-delay',type=int,choices=range(61),default=0);p.add_argument('--seed-poison',type=int,choices=(0,1,2),default=0);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sav=sp.Sav(a.base.read_bytes());b=sav.buffer(0);sb=sp.SAVEBLOCK_OFF;u=sb+0x2c0
 struct.pack_into('<I',b,sb+8,TAG|71200);b[sb+0x1f8:sb+0x200]=bytes([0,1,2,3,255,255,255,255]);assert struct.unpack_from('<I',b,u+0xf8)[0]==1 and b[u+0x118]==1 and recovery(bytes(b[sb+20:sb+280]))==[]
 index=int(a.case.startswith('blight-'));held=3 if index else 1;active=2 if a.case=='blight-unleash' else (1 if index or a.case=='unleash' else 0)
 struct.pack_into('<I',b,u+0xf8,held);b[u+0x118]=held.bit_count();struct.pack_into('<I',b,u+0x108,active);b[u+0x11c]=active.bit_count()
 if a.case=='blight-unleash':struct.pack_into('<BBBb',b,sb+20,0,0,0,-1);struct.pack_into('<i',b,sb+276,1)
 if not a.case.endswith('unleash'):struct.pack_into('<BBBb',b,sb+20,0,index,0,-1);struct.pack_into('<i',b,sb+276,1)
 if a.seed_poison:b[u+0x131]=a.seed_poison
 sav.store(0,b);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc=json.loads((Path(__file__).parent/'scenarios/pass457/blackmere-first-visit-theft.json').read_text());sc['name']='djinn-native-'+a.case;sc['steps']=[];sc['start']['flags']+=['0x3','0x873'];sc['start']['clear']+=['0x160','0x161','0x162','0x163','0x15f']
 r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rep['ok']=False;rep['pre_command_delay']=a.pre_command_delay;rep['seed_poison']=a.seed_poison;rows=[]
 try:
  r.make_save();r.start_session(r.save);r.boot();reader=BattleReader(r.g,r.sym)
  for i in range(120):
   if reader.scene()==510:break
   assert reader.scene()==r.scene_id('SceneId_WorldMap');r.s.press('DOWN' if i%2==0 else 'UP',hold=.45,wait=.10)
  assert reader.scene()==510
  def observe(label):
   addr=r.sym['gSaveBlock'];raw=r.g.read(addr+0x2c0,0x14c);m=menu(reader)
   row=dict(label=label,frame=r.s.frames,engine=int.from_bytes(r.g.read(r.sym['gPlayTimeFrames'],4),'little'),phase=phase(int.from_bytes(r.g.read(addr+8,4),'little')),menu=m['phase'],actor=m['actor'],held=struct.unpack_from('<I',raw,0xf8)[0],set=struct.unpack_from('<I',raw,0x108)[0],count=raw[0x11c],class_id=raw[0x129],stats=list(struct.unpack_from('<hhhhHHH',raw,0x34)),recovery=recovery(r.g.read(addr+20,260)),battle=reader.snapshot(),actions=actions(reader));
   if row['battle'].get('active'):
    base=reader._ptr('gEnemyUnits'); row['enemy_status']=[dict(unit=x['unit'],poison=r.g.read(base+x['unit']*0x14c+0x131,1)[0],hp=x['hp'],hp_max=x['hp_max']) for x in row['battle']['enemies']]
   row['actor_poison']=raw[0x131]
   rows.append(row);return row
  for i in range(600):
   if menu(reader)['phase']=='party':break
   tap(r.s,'A',.15)
  else:raise AssertionError('party menu not reached')
  r.s.run(a.pre_command_delay);start=observe('party');r.shot('party');assert start['actor_poison']==a.seed_poison
  assert start['held']==held and start['set']==active,start
  c=dict(schema=1,unit=0,element=0,index=index,held=start['held'],set=start['set'],recovery=start['recovery'],target_ok=True);model=djinn_state.review(c);(a.out/'contract.json').write_text(json.dumps(c,indent=2));rep['model']=model;assert model['djinn']['name']==('Blight' if index else 'Mire')
  tap(r.s,'A',.5);assert menu(reader)['actor']==0
  for _ in range(2):tap(r.s,'RIGHT',.2)
  tap(r.s,'A',.5);r.shot('djinn-list');observe('djinn-list');
  if index:tap(r.s,'DOWN',.2)
  r.shot('preview');tap(r.s,'A',.5);r.shot('selected')
  for _ in range(5):
   row=observe('confirm')
   if any(x['unit']==0 and x['kind']==5 and x['parameter']==index for x in row['actions']):break
   assert row['actor']==0,(row['menu'],row['actor']);tap(r.s,'A',.35)
  else:raise AssertionError('requested Djinn command not queued')
  rep['queued']=row['actions'];r.shot('queued')
  for _ in range(3):
   m=menu(reader);assert m['phase']=='member' and m['actor']!=0,m
   select(r.s,reader,'defend',a.out,len(rows));observe('defend')
  for i in range(3600):
   assert reader.scene()==510,'battle ended before command observation'
   row=observe('playback')
   if i%30==0:r.shot(f'playback-{i:04}')
   if row['menu']=='party' and i>10:break
   if i%12==0:r.s.press('A',wait=0,hold=1/60)
   else:r.s.run(1)
  else:raise AssertionError('next turn not reached')
  end=rows[-1];r.shot('end');rep['before']={k:start[k] for k in ('set','count','class_id','stats','recovery','battle')};rep['after']={k:end[k] for k in rep['before']};assert end['set']==model['set_after'] and end['count']==model['count_after'] and end['recovery']==model['recovery_after'],rep['after']
  rep['class_model_before']=djinn_state.class_for(0,[start['count'],0,0,0]);rep['class_model_after']=djinn_state.class_for(0,[end['count'],0,0,0]);assert start['class_id']==rep['class_model_before']['class_id'] and end['class_id']==rep['class_model_after']['class_id'];rep['clock_ticks']=elapsed(start['phase'],end['phase']);rep['frames']=end['frame']-start['frame'];rep['engine_frames']=end['engine']-start['engine'];assert rep['clock_ticks']==rep['frames'];rep['ok']=True
 except Exception as e:
  import traceback
  rep['error']=repr(e);rep['traceback']=traceback.format_exc()
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';r.write_report();(a.out/'trace.json').write_text(json.dumps(rows,indent=2))
 print(json.dumps({k:rep.get(k) for k in ('ok','error','before','after','frames','engine_frames','clock_ticks')}));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
