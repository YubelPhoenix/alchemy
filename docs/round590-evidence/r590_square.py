#!/usr/bin/env python3
"""Native square blocking: exact hardware OBJ masks, dialogue windows and return.
Seeded optional diagnostic, no live writes. Never infer visibility from missing masks.
"""
import argparse,copy,json,struct,sys
from pathlib import Path
from ashfall_runner import Run
from headless.headless_driver import KEYMASK
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp
sys.path.insert(0,str(Path.cwd()/'tools/ashfall_devkit/scene'))
from native_cinematic import sample,align_hardware_actors
from native_obj_pixels import sample_masks,summarize_masks
IDS={'leader':0,'candlekeeper':16,'bellwitness':17}
APPROACH={'south':([136,108],'UP','DOWN'),'north':([136,68],'DOWN','UP'),'east':([156,88],'LEFT','RIGHT'),'west':([116,88],'RIGHT','LEFT'),
 'southwest':([122,102],'UP+RIGHT','DOWN+LEFT'),'southeast':([150,102],'UP+LEFT','DOWN+RIGHT'),
 'northwest':([122,74],'DOWN+RIGHT','UP+LEFT'),'northeast':([150,74],'DOWN+LEFT','UP+RIGHT')}

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--approach',choices=APPROACH,default='south');p.add_argument('--control',action='store_true');p.add_argument('--initial',type=int,default=30120);p.add_argument('--motion',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 pos,approach,leave=APPROACH[a.approach]
 pos=[pos[0],pos[1]+32]
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|a.initial);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 scene='SceneId_NorthroadCaerVareth';sc={'name':'capital-square-staging-'+a.approach,'start':{'mode':'diagnostic','scene':scene,'entrance':1,'xz':pos,'flags':['0x96f','0x89f','0xea0','0xea1','0xea4','0xb13']},'steps':[]};r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];masks_rows=[];rep['ok']=False;previous=None;motion=[]
 def observe(label):
  st=r.snap();clock=phase(int.from_bytes(r.g.read(r.sym['gSaveBlock']+8,4),'little'));fw=int.from_bytes(r.g.read(r.sym['gFieldWork'],4),'little'); speaker=int.from_bytes(r.g.read(fw+0x1f4,4),'little'); nxt=int.from_bytes(r.g.read(fw+0x1d8,2),'little');q=dict(label=label,clock=clock,scene=st['scene'],talk=st['talk_actor'],speaker=speaker,next_message=nxt,x=st['x'],z=st['z']);rows.append(q);return q
 def capture(label):
  nonlocal previous
  s=sample(r.s,r.sym,IDS);raw=copy.deepcopy(s)
  if previous is not None:s['hardware_alignment']=align_hardware_actors(previous,s)
  previous=raw
  masks=sample_masks(r.g,s['actors']);s['obj_pixels']=summarize_masks(masks);s['label']=label
  win=s['live_windows'][0] if len(s['live_windows'])==1 and s['live_windows'][0]['frame']==0 else None
  s['window_pixels']={n:sum(win['rect'][0]<=x<win['rect'][2] and win['rect'][1]<=y<win['rect'][3] for x,y in mask) for n,mask in masks.items()} if win else None
  masks_rows.append(s);return s
 def hold(speaker,label):
  nonlocal previous
  r.s.run(30);previous=sample(r.s,r.sym,IDS)
  q=observe(label+'-start');assert q['talk']==16 and q['speaker']==speaker,q
  previous_label=label
  for i in range(120):
   r.s.run(1);capture(previous_label)
  held=observe(label+'-held');assert held['talk']==16 and held['speaker']==speaker and elapsed(q['clock'],held['clock'])==0; r.shot(label+'-held')
 def advance_motion(frames,label):
  if not a.motion:r.s.run(frames);return
  for i in range(frames):
   r.s.run(1)
   if i%2==0:
    q=sample(r.s,r.sym,IDS);q['label']=label;name=f'motion-{len(motion):04d}.png';q['png']=name;r.s.frame().save(a.out/name);motion.append(q)
 def press_motion(label,wait):
  if not a.motion:r.s.press('A',wait=wait);return
  r.s._keys(KEYMASK['A']);advance_motion(7,label);r.s._keys(0);advance_motion(round(wait*60),label)
 def wait_message(speaker,next_id):
  for i in range(80):
   q=observe('wait-message')
   if q['talk']==16 and q['speaker']==speaker and q['next_message']==next_id:return q
   advance_motion(6,'stage')
  raise AssertionError(('message timeout',speaker,q))
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id(scene)
  original=sample(r.s,r.sym,IDS);assert original['actors']['candlekeeper']['xyz'][::2]==[136,120],original['actors']['candlekeeper'];r.s.hold(approach.split('+'),14);press_motion('stage',.2);q=wait_message(16,13333);r.shot('first');hold(16,'first')
  for i in range(10):
   r.s.press('A',wait=.3);q=observe(f'advance-{i}')
   if q['speaker']==17 and q['talk']==16:break
  wait_message(17,13334);r.shot('second');hold(17,'second')
  for i in range(10):
   press_motion('return',.3);q=observe(f'finish-{i}')
   if q['talk'] is None:break
  advance_motion(90,'return');q=observe('released');r.shot('released');assert q['talk'] is None,q
  restored=sample(r.s,r.sym,IDS);assert all(abs(a-b)<0.1 for a,b in zip(restored['actors']['candlekeeper']['xyz'][::2],[136,120])),restored['actors']['candlekeeper'];assert restored['actors']['bellwitness']['xyz']==original['actors']['bellwitness']['xyz'];r.s.hold(leave.split('+'),12);done=observe('walk');r.shot('walk');assert (done['x'],done['z'])!=(q['x'],q['z']) and elapsed(q['clock'],done['clock'])==12,(q,done)
  metrics={}
  for label in ('first','second'):
   data=[x for x in masks_rows if x['label']==label];unknown=[s['frame'] for s in data if set(s['obj_pixels']['actors'])!=set(IDS) or not all(v['opaque'] for v in s['obj_pixels']['actors'].values()) or s['window_pixels'] is None];clipped=sum(any(v['opaque']!=v['onscreen'] for v in s['obj_pixels']['actors'].values()) for s in data);peak=max((v['overlap'] for s in data for v in s['obj_pixels']['pairs']),default=0);window_peak=max((v for s in data for v in (s['window_pixels'] or {}).values()),default=0);stage_x=sorted({s['actors']['candlekeeper']['xyz'][0] for s in data}); metrics[label]=dict(samples=len(data),unknown_frames=unknown,clipped_samples=clipped,peak_pair_overlap=peak,peak_window_overlap=window_peak,candlekeeper_x=stage_x)
  rep.update(speakers=[16,17],clock_paused=True,control_returned=True,anchor_restored=True,metrics=metrics,approach=a.approach,control=a.control)
  assert all(m['samples']==120 and not m['unknown_frames'] for m in metrics.values()),metrics
  if not a.control:
   assert all(not m['clipped_samples'] and m['peak_pair_overlap']==m['peak_window_overlap']==0 and all(abs(x-(160 if a.approach in ('west','southwest','northwest') else 112))<0.1 for x in m['candlekeeper_x']) for m in metrics.values()),metrics
  if a.motion:
   for label in ('stage','return'):
    moving=[q['actors']['candlekeeper'] for q in motion if q['label']==label and q['actors']['candlekeeper'] and q['actors']['candlekeeper'].get('animation',{}).get('number')==2]
    assert len({q['animation']['frame'] for q in moving})>=2,(label,'native walk poses absent')
   rep['motion_samples']=len(motion)
  rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));(a.out/'masks.json').write_text(json.dumps(masks_rows));(a.out/'motion.json').write_text(json.dumps(motion));r.write_report()
 print(json.dumps({k:rep.get(k) for k in ('ok','error','speakers','metrics','anchor_restored')},indent=2));return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
