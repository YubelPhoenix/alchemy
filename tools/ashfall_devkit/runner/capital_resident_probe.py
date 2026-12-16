#!/usr/bin/env python3
"""Read-only native existing resident routine; seeded diagnostic, ordinary inputs only."""
import argparse,json,struct,math,gzip
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=('day','night','control','contact','dusk'),required=True);p.add_argument('--travel',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 initial={'night':90000,'dusk':64580,'contact':29700}.get(a.case,30000);xz=[232,344] if a.case=='contact' else [152,344]
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|initial);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 scene='SceneId_NorthroadCaerVareth';sc={'name':'capital-resident-'+a.case,'start':{'mode':'diagnostic','scene':scene,'entrance':1,'xz':xz,'flags':['0x96f','0x89f']},'steps':[]};r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def actor(id):
  address=ptr(ptr(r.sym['gFieldWork'])+0x14+4*id);assert 0x02000000<=address<0x02040000-0x70
  b=r.g.read(address,0x70);x,y,z=struct.unpack_from('<iii',b,8);sprite=struct.unpack_from('<I',b,0x50)[0];entry=ptr(sprite+0x28);data=r.g.read(entry,0x18)
  return dict(x=x/65536,z=z/65536,y=y/65536,radius=struct.unpack_from('<H',b,0x20)[0],vx=struct.unpack_from('<i',b,0x24)[0]/65536,facing=struct.unpack_from('<H',b,6)[0],collision=b[0x59],paused=b[0x5b],refused=b[0x60],sprite=struct.unpack_from('<H',data)[0],frame=data[0x16],animation=r.g.read(sprite+0x24,1)[0])
 def observe(label):
  st=r.snap();npc=actor(8);leader=actor(0);row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],talk=st['talk_actor'],npc=npc,leader=leader,distance=math.hypot(npc['x']-leader['x'],npc['z']-leader['z']));rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(30);before=observe('before');r.shot('before');assert before['scene']==r.scene_id(scene)
  for i in range(1,601):
   r.s.run(1);observe('hold-%03d'%i)
   if i%8==0:r.shot('hold-%03d'%i)
  end=rows[-1];held=rows[:];npcs=[q['npc'] for q in held];east=[b for b in npcs if b['vx']>0 and b['animation']==2];west=[b for b in npcs if b['vx']<0 and b['animation']==2]
  rep.update(held_engine_frames=end['engine']-before['engine'],held_clock_ticks=elapsed(before['phase'],end['phase']),x_range=[min(b['x'] for b in npcs),max(b['x'] for b in npcs)],east_samples=len(east),west_samples=len(west),walk_frames=sorted({b['frame'] for b in east+west}),min_distance=min(q['distance'] for q in held),sprite_ids=sorted({b['sprite'] for b in npcs}),collision_values=sorted({b['collision'] for b in npcs}),final_x=end['npc']['x'])
  assert rep['held_engine_frames']==rep['held_clock_ticks']==600,rep
  assert all(q['scene']==before['scene'] and q['leader']['x']==before['leader']['x'] and q['leader']['z']==before['leader']['z'] for q in held)
  assert all(200<=b['x']<=216 and b['z']==344 and b['sprite']==164 and b['collision']&1 and not b['collision']&8 for b in npcs),rep
  assert all(b['facing']==0 for b in east) and all(b['facing']==32768 for b in west),rep
  if a.case=='day':assert rep['x_range']==[200,216] and east and west and len(rep['walk_frames'])>=3,rep
  elif a.case in ('night','control'):assert rep['x_range']==[200,200] and not east and not west,rep
  elif a.case=='dusk':assert before['phase']<64800<end['phase'] and end['npc']['x']==200 and not any(q['npc']['vx']>0 for q in held if q['phase']>64900),rep
  elif a.case=='contact':assert rep['min_distance']>=18 and rep['x_range'][1]<216 and east,rep
  r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106);r.s.run(120);paused=observe('menu-held');r.shot('menu');assert elapsed(menu['phase'],paused['phase'])==0 and menu['npc']['x']==paused['npc']['x'];r.s.press('B',wait=1.5);assert not r.flag(0x106)
  rep['menu_clock_ticks']=0
  if a.case=='contact':
   r.s.hold(('LEFT',),12);r.s.press('A',wait=.5);talk=observe('talk');r.shot('talk');assert talk['talk']==8 and talk['npc']['paused'],talk
   r.s.run(120);during=observe('talk-held');assert elapsed(talk['phase'],during['phase'])==0 and talk['npc']['x']==during['npc']['x'];r.shot('talk-held')
   for _ in range(5):
    r.s.press('A',wait=.4)
    if r.snap()['talk_actor'] is None:break
   done=observe('talk-ended');r.shot('talk-ended');assert done['talk'] is None,done
   rep['original_talk']=True
  if a.travel:
   assert a.case=='day'
   for tx,tz in ((104,344),(104,328)):
    reached=r.walk(tx,tz,tol=4,budget=100);assert reached['scene']==r.scene_id(scene) and abs(reached['x']-tx)<=4 and abs(reached['z']-tz)<=4,reached
   r.s.press('UP',hold=.45,wait=1.5);r.s.run(60);inside=observe('inside');r.shot('inside');assert inside['scene']==r.scene_id('SceneId_NorthroadCaerVarethIn01') and inside['npc']['sprite']!=164 and [inside['npc']['x'],inside['npc']['z']]==[120,88],inside
   r.s.run(600);inside2=observe('inside-held');assert inside2['npc']['x']==inside['npc']['x'] and inside2['npc']['z']==inside['npc']['z'] and inside2['engine']-inside['engine']==elapsed(inside['phase'],inside2['phase'])==600,inside2
   r.s.press('DOWN',hold=.45,wait=1.5);r.s.run(60);outside=observe('returned');r.shot('returned');assert outside['scene']==r.scene_id(scene) and outside['npc']['sprite']==164,outside
   r.s.run(60);res=observe('return-start');ss=[]
   for i in range(600):
    r.s.run(1);ss.append(observe('return-%03d'%i))
   assert ss[-1]['engine']-res['engine']==elapsed(res['phase'],ss[-1]['phase'])==600
   assert min(q['npc']['x'] for q in ss)==200 and max(q['npc']['x'] for q in ss)==216
   rep['travel']={'interior_ordinary_resident_unchanged':True,'return_original_resident_route':True,'two_extra_strict_holds':True}
  rep['ok']=True
 except Exception as e:
  import traceback; traceback.print_exc();rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json.gz').write_bytes(gzip.compress(json.dumps(rows).encode()));r.write_report()
 print(json.dumps({k:v for k,v in rep.items() if k not in ('evidence','start','steps','boot_inputs','diagnostic_build_stamp')},indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
