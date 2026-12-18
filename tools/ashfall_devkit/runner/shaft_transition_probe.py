#!/usr/bin/env python3
"""Earn existing Force lens, observe staged floor grades and restore through cartridge Continue."""
import argparse,json,struct,gzip,sys
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scene"))
from native_cinematic import window,ptr_ok,sample
from native_obj_pixels import sample_masks,summarize_masks


def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--control',action='store_true');p.add_argument('--last-lens',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sc=json.loads((Path(__file__).parent/'scenarios/pass459/round190/force.json').read_text());sc['name']='shaft-transition';sc['steps']=[]
 if not a.last_lens:
  for f in ('0xce7','0xce9'):sc['start']['flags'].remove(f);sc['start']['clear'].append(f)
 r=Run(sc,a.rom,a.elf,'.',a.out,a.base,'headless');r.s=None;rep=r.rep;rep['ok']=False;rows=[];visual=[]
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def cells(x,z,n):return list(struct.unpack('<%dI'%n,r.g.read(0x02010000+4*(128*z+x),4*n)))
 def live_windows():
  ww=ptr(r.sym['gWindowWork'])
  if not ptr_ok(ww,0x620):return []
  return [w for i in range(8) if (w:=window(r.g,ww+0x500+i*0x24,ww)) is not None]
 def observe(label):
  st=r.snap([0xce7,0xce8,0xce9,0xcea]);cur=sum((cells(39,z,3) for z in range(5,8)),[])
  donors=[cells(96,y,9) for y in (4,5,3)];stage=next((i+1 for i,d in enumerate(donors) if cur==d),0)
  q=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),clock=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],flags=st['flags'],open=r.dialogue_open(),window=any(w["frame"]==0 for w in live_windows()),current=cur,stage=stage);rows.append(q);return q
 def visual_sample(label,stage):
  obs=sample(r.s,r.sym,{'leader':0,'lens':9})
  masks=sample_masks(r.g,obs['actors']); summary=summarize_masks(masks)
  live=[w for w in obs['live_windows'] if w['frame']==0]
  overlap={n:sum(w['rect'][0]<=x<w['rect'][2] and w['rect'][1]<=y<w['rect'][3] for x,y in mask for w in live) for n,mask in masks.items()}
  visual.append(dict(label=label,stage=stage,camera=obs['camera_xyz'],masks=summary,window_overlap=overlap))
 def hold(label):
  r.s.run(60);before=observe(label+'-start');r.shot(label+'-start');r.s.run(600);end=observe(label+'-end');r.shot(label+'-end')
  assert before['stage']==end['stage']==3 and before['current']==end['current']
  pair=[end['engine']-before['engine'],elapsed(before['clock'],end['clock'])];rep.setdefault('holds',{})[label]=pair;assert pair==[600,600],pair
 def walk(x,z):
  st=r.walk(x,z,tol=4,budget=180);assert st['scene']==r.scene_id('SceneId_ObservatoryHall') and abs(st['x']-x)<=4 and abs(st['z']-z)<=4,st
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('locked');r.shot('locked');assert before['stage']==0 and not r.flag(0xce8)
  r.s.hold(['UP'],14);r.s.run(36);ready=observe('ready');r.shot('ready')
  r.s.hold(['L'],1);prev=-1
  for i in range(900):
   q=observe(f'cast-{i:03d}')
   if i%4==0 or q['stage']!=prev:
    r.shot(q['label'])
    if q['stage'] in (1,2,3) and not a.control:visual_sample(q['label'],q['stage'])
   prev=q['stage']
   if q['window'] and q['stage']==3 and r.flag(0xcea)==a.last_lens:break
   r.s.run(1)
  seq=[v['stage'] for v in rows if v['label'].startswith('cast-')];seq=[v for i,v in enumerate(seq) if i==0 or v!=seq[i-1]];rep['stages']=seq
  assert q['window'] and r.flag(0xce8),q;assert seq==([0,3] if a.control else [0,1,2,3]),seq
  if not a.control:
   for st in (1,2):
    vals=[v for v in rows if v['stage']==st];assert len(vals)>=12, (st,len(vals));assert len({v['clock'] for v in vals})==1,'clock advanced during cinematic'
    assert all(v['current']==vals[0]['current'] for v in vals)
  assert r.flag(0xcea)==a.last_lens
  r.s.run(60);reading=observe('reading');r.shot('reading');visual_sample('reading',3);assert reading['window'];r.s.run(120);held=observe('reading-held');assert held['window'] and elapsed(reading['clock'],held['clock'])==0; visual_sample('reading-held',3); r.shot('reading-held'); r.step(0,{'free':True,'max':14,'wait':0.5,'reject_menu':True});assert not r.dialogue_open();hold('earned')
  # Retain exact flag through native cartridge save/continue; no injected writes after boot.
  flags=['0xce8']+(['0xce7','0xce9','0xcea'] if a.last_lens else [])
  r.step(100,{'native_save':{'flags':flags}});r.step(101,{'reload':{'scene':'SceneId_ObservatoryHall','flags':{f:1 for f in flags}}});hold('continued')
  assert r.actor_xz(9)==[648,152] or tuple(r.actor_xz(9))==(648,152),r.actor_xz(9)
  if a.last_lens and not a.control:
   walk(648,280);walk(280,280);walk(280,72)
   r.step(102,{'until':{'scene':'SceneId_ObservatoryAscent','flags':{'0xcea':1}},'press':'UP','hold':0.32,'wait':0.5,'max':20});r.shot('ascent-transfer')
   st=r.walk(168,296,tol=5,budget=80);assert st['scene']==r.scene_id('SceneId_ObservatoryAscent'),st
   r.step(103,{'until':{'scene':'SceneId_ObservatoryHall','flags':{'0xcea':1}},'press':'DOWN','hold':0.32,'wait':0.5,'max':20});r.shot('hall-return');hold('returned')
  def clear_sample(v):
   actors=v['masks']['actors'];return set(actors)=={'leader','lens'} and all(x['opaque'] and x['opaque']==x['onscreen'] for x in actors.values()) and not any(v['window_overlap'].values()) and not any(x['overlap'] for x in v['masks']['pairs'])
  if not a.control:
   settled=[v for v in visual if abs(v['camera'][2]-144)<1 and abs(v['camera'][0]-648)<1]
   rep['focus_clear_samples']={str(stage):sum(clear_sample(v) for v in settled if v['stage']==stage) for stage in (1,2,3)}
   assert all(rep['focus_clear_samples'].values()),rep['focus_clear_samples']
   assert all(clear_sample(v) for v in visual if v['label'].startswith('reading')),[v for v in visual if v['label'].startswith('reading')]
  rep['ok']=True
 except Exception as e:
  import traceback;traceback.print_exc();rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json.gz').write_bytes(gzip.compress(json.dumps(rows).encode()));(a.out/'visual.json').write_text(json.dumps(visual,indent=2));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','stages','holds')},indent=2));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
