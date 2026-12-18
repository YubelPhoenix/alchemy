#!/usr/bin/env python3
"""Read-only native domestic cat probe, seeded capital garden, not natural run."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=('control','day','night'),required=True);p.add_argument('--travel',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|(90000 if a.case=='night' else 30000));sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 sc={'name':'capital-cat-'+a.case,'start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth','entrance':1,'xz':[520,360],'flags':['0x96f','0x89f']},'steps':[]};r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def ram(addr,n):return 0x02000000<=addr and addr+n<=0x02040000 or 0x03000000<=addr and addr+n<=0x03008000
 def observe(label):
  st=r.snap();pool=ptr(r.sym['gActors']);assert ram(pool,64*0x70);raw=r.g.read(pool,64*0x70);cats=[]
  for i in range(64):
   b=raw[i*0x70:(i+1)*0x70]
   if not int.from_bytes(b[:4],'little'):continue
   sprite=struct.unpack_from('<I',b,0x50)[0]
   if not ram(sprite,0x38):continue
   entry=ptr(sprite+0x28)
   if not ram(entry,0x18) or int.from_bytes(r.g.read(entry,2),'little')!=136:continue
   x,y,z=struct.unpack_from('<iii',b,8);vx=struct.unpack_from('<i',b,0x24)[0];facing=struct.unpack_from('<H',b,6)[0];anim=r.g.read(entry,0x18);cats.append(dict(slot=i,x=x/65536,y=y/65536,z=z/65536,vx=vx/65536,facing=facing,collision=b[0x59],frame=anim[0x16],animation=r.g.read(sprite+0x24,1)[0]))
  row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],cats=cats);rows.append(row);return row
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id('SceneId_NorthroadCaerVareth')
  for i in range(0,600,4):
   r.s.run(4);observe('hold-%03d'%i);r.shot('hold-%03d'%i)
  end=observe('perf-after');r.shot('perf-after');r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106);r.s.run(120);paused=observe('menu-held');r.s.press('B',wait=1.5);observe('resumed');assert not r.flag(0x106)
  held=rows[:152];cat=[b for row in held for b in row['cats']];peak=max(len(row['cats']) for row in held);rep.update(peak_cat=peak,held_engine_frames=end['engine']-before['engine'],held_clock_ticks=elapsed(before['phase'],end['phase']),menu_clock_ticks=elapsed(menu['phase'],paused['phase']))
  assert peak==int(a.case!='control');assert rep['held_engine_frames']==600 and rep['held_clock_ticks']==600 and rep['menu_clock_ticks']==0
  assert all(row['scene']==before['scene'] and row['x']==before['x'] and row['z']==before['z'] for row in held)
  if cat:
   east=[b for b in cat if b['vx']>0];west=[b for b in cat if b['vx']<0];rep.update(east_samples=len(east),west_samples=len(west),x_range=[min(b['x'] for b in cat),max(b['x'] for b in cat)],walk_frames=sorted({b['frame'] for b in east+west}),facing_values=sorted({b['facing'] for b in east+west}))
   assert east and west and all(b['facing']==0 for b in east) and all(b['facing']==32768 for b in west),'heading mismatch'
   assert all(488<=b['x']<=552 and b['z']==392 and b['collision']==0x89 for b in cat),'route or collision mismatch'
   assert all(b['animation']==2 for b in east+west),'not native walk animation';assert len(rep['walk_frames'])>=3
  if a.travel:
   assert a.case!='control'
   # Ordinary controller walk to a pre-existing reciprocal door; no scene writes.
   for tx,tz in ((520,328),(472,328)):
    reached=r.walk(tx,tz,tol=4,budget=60);assert reached['scene']==before['scene'] and abs(reached['x']-tx)<=4 and abs(reached['z']-tz)<=4
    observe('walk-%d-%d'%(tx,tz));r.shot('walk-%d-%d'%(tx,tz))
   r.s.press('UP',hold=.45,wait=1.5);r.s.run(60);inside=observe('inside');r.shot('inside');assert inside['scene']==r.scene_id('SceneId_NorthroadCaerVarethIn03') and not inside['cats'],'cat persisted into interior'
   r.s.press('DOWN',hold=.45,wait=1.5);r.s.run(60);outside=observe('returned');r.shot('returned');assert outside['scene']==before['scene'] and len(outside['cats'])==1,'cat not recreated exactly once'
   rep['travel']={'camera_walk_and_reciprocal_door':True,'interior_cat_count':len(inside['cats']),'return_cat_count':len(outside['cats'])}
  rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps(rep,indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
