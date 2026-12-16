#!/usr/bin/env python3
"""Read-only native wind velocity/clock probe on copied diagnostic saves."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
from atmosphere.weather import velocity
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=('smoke','firefly','control'),required=True);p.add_argument('--travel',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 target=285 if a.case=='firefly' else 222
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|(90000 if target==285 else 30000));sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc={'name':'capital-wind-'+a.case,'start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth','entrance':1,'xz':[520,392] if target==285 else [648,248],'flags':['0x96f','0x89f']},'steps':[]};r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def ram(addr,n):return 0x02000000<=addr and addr+n<=0x02040000 or 0x03000000<=addr and addr+n<=0x03008000
 def observe(label):
  st=r.snap();pool=ptr(r.sym['gActors']);assert ram(pool,64*0x70);raw=r.g.read(pool,64*0x70);actors=[]
  for i in range(64):
   b=raw[i*0x70:(i+1)*0x70]
   if not int.from_bytes(b[:4],'little'):continue
   sprite=struct.unpack_from('<I',b,0x50)[0]
   if not ram(sprite,0x38):continue
   entry=ptr(sprite+0x28)
   if not ram(entry,0x18) or int.from_bytes(r.g.read(entry,2),'little')!=target:continue
   x,y,z=struct.unpack_from('<iii',b,8);vx=struct.unpack_from('<i',b,0x24)[0];actors.append(dict(slot=i,x=x/65536,y=y/65536,z=z/65536,vx=vx,collision=b[0x59]))
  row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],actors=actors);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id('SceneId_NorthroadCaerVareth')
  for i in range(4,1201,4):
   r.s.run(4);row=observe('hold-%04d'%i)
   if i%8==0 and (150<=row['phase']%1200<=450 or 750<=row['phase']%1200<=1050):r.shot(row['label'])
  end=rows[-1];r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106);r.s.run(120);paused=observe('menu-held');r.s.press('B',wait=1.5);observe('resumed');assert not r.flag(0x106)
  held=rows[:301]; mid=held[150];samples=[(row,b) for row in held for b in row['actors']];peak=max(len(row['actors']) for row in held);east=sum(b['vx']>0 for row,b in samples);west=sum(b['vx']<0 for row,b in samples)
  errors=[min(abs(b['vx']-int(velocity((row['phase']-d)%108000)/(2 if target==285 else 1))) for d in range(-1,6)) for row,b in samples]
  rep.update(peak=peak,positive=len(samples),east=east,west=west,max_velocity_error=max(errors,default=None),engine_halves=[mid['engine']-before['engine'],end['engine']-mid['engine']],clock_halves=[elapsed(before['phase'],mid['phase']),elapsed(mid['phase'],end['phase'])],menu_clock_ticks=elapsed(menu['phase'],paused['phase']))
  assert peak==1 and samples and all(not b['collision'] for row,b in samples)
  assert rep['engine_halves']==[600,600] and rep['clock_halves']==[600,600] and rep['menu_clock_ticks']==0
  assert all(row['scene']==before['scene'] and row['x']==before['x'] and row['z']==before['z'] for row in held)
  if a.case=='control':assert all(b['vx']==8192 for row,b in samples)
  else:assert east and west and max(errors)<=1,'native velocity disagrees with authored profile'
  if a.travel:
   assert a.case=='firefly'
   for tx,tz in ((520,328),(472,328)):
    reached=r.walk(tx,tz,tol=4,budget=60);assert reached['scene']==before['scene'] and abs(reached['x']-tx)<=4 and abs(reached['z']-tz)<=4
   r.s.press('UP',hold=.45,wait=1.5);r.s.run(60);inside=observe('inside');r.shot('inside');assert inside['scene']==r.scene_id('SceneId_NorthroadCaerVarethIn03') and not inside['actors']
   r.s.press('DOWN',hold=.45,wait=1.5);r.s.run(60);outside=observe('returned');assert outside['scene']==before['scene']
   for tx,tz in ((520,328),(520,392)):
    reached=r.walk(tx,tz,tol=4,budget=60);assert reached['scene']==before['scene'] and abs(reached['x']-tx)<=4 and abs(reached['z']-tz)<=4
   travel=[]
   for j in range(32):
    r.s.run(4);travel.append(observe('return-hold-%02d'%j))
   good=[(row,b) for row in travel for b in row['actors']];assert good and max(len(row['actors']) for row in travel)==1
   assert all(min(abs(b['vx']-int(velocity((row['phase']-d)%108000)/2)) for d in range(-1,6))<=1 for row,b in good)
   r.shot('returned-garden');rep['travel']={'interior_particle_count':len(inside['actors']),'return_peak':max(len(row['actors']) for row in travel),'return_profile_samples':len(good)}
  rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps(rep,indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
