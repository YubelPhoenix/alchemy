#!/usr/bin/env python3
"""Seeded native contact regression; controller only after boot, no RAM writes."""
import argparse,json,struct,math
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument('--case',choices=('control','blocked','approach','spawn','patrol'),required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
 sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|30000);sav.store(0,buf);seed=a.out/'seed.sav';seed.write_bytes(sav.d)
 xz={'control':[520,392],'blocked':[520,392],'approach':[488,360],'spawn':[488,392],'patrol':[520,360]}[a.case]
 sc={'name':'capital-cat-contact-'+a.case,'start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth','entrance':1,'xz':xz,'flags':['0x96f','0x89f']},'steps':[]};r=Run(sc,a.rom,a.elf,'.',a.out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
 def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
 def ram(addr,n):return 0x02000000<=addr and addr+n<=0x02040000 or 0x03000000<=addr and addr+n<=0x03008000
 def observe(label):
  st=r.snap();pool=ptr(r.sym['gActors']);assert ram(pool,64*0x70);raw=r.g.read(pool,64*0x70);cats=[]
  leader=ptr(ptr(r.sym['gFieldWork'])+20);assert ram(leader,0x70);lb=r.g.read(leader,0x70);lr=struct.unpack_from('<H',lb,0x20)[0]
  for i in range(64):
   b=raw[i*0x70:(i+1)*0x70]
   if not int.from_bytes(b[:4],'little'):continue
   sprite=struct.unpack_from('<I',b,0x50)[0]
   if not ram(sprite,0x38):continue
   entry=ptr(sprite+0x28)
   if not ram(entry,0x18) or int.from_bytes(r.g.read(entry,2),'little')!=136:continue
   x,y,z=struct.unpack_from('<iii',b,8);vx=struct.unpack_from('<i',b,0x24)[0];facing=struct.unpack_from('<H',b,6)[0];anim=r.g.read(entry,0x18);radius=struct.unpack_from('<H',b,0x20)[0];dist=math.hypot(x/65536-st['x'],z/65536-st['z']);cats.append(dict(slot=i,x=x/65536,y=y/65536,z=z/65536,vx=vx/65536,facing=facing,collision=b[0x59],radius=radius,frame=anim[0x16],animation=r.g.read(sprite+0x24,1)[0],distance=dist))
  row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],leader_radius=lr,leader_collision=lb[0x59],cats=cats);rows.append(row);return row
 def advance(n,label,keys=()):
  for i in range(n):
   if keys:r.s.hold(keys,1)
   else:r.s.run(1)
   observe(f'{label}-{i:03d}')
   if i%8==0:r.shot(f'{label}-{i:03d}')
 try:
  r.make_save();r.start_session(r.save);r.boot();r.s.run(30);before=observe('before');r.shot('before');assert before['scene']==r.scene_id('SceneId_NorthroadCaerVareth');assert abs(before['x']-xz[0])<2 and abs(before['z']-xz[1])<2
  if a.case=='approach':
   advance(24,'approach',('DOWN',));advance(20,'wait');advance(24,'retreat',('UP',));advance(104,'detour-east',('RIGHT',));advance(64,'detour-down',('DOWN',));advance(120,'settle')
  elif a.case=='spawn':
   advance(120,'occupied');assert not any(row['cats'] for row in rows),'spawned on Isaac';advance(24,'clear',('UP',));advance(120,'reappear')
  else:advance(600,'hold')
  end=observe('end');r.shot('end');cats=[(row,b) for row in rows for b in row['cats']];assert cats,'missing cat';rep.update(peak_cat=max(len(row['cats']) for row in rows),min_distance=min(b['distance'] for row,b in cats),near_samples=sum(b['distance']<8 for row,b in cats),leader_radius=before['leader_radius'],leader_collision=before['leader_collision'],cat_radius=cats[0][1]['radius'],cat_flags=cats[0][1]['collision'],x_range=[min(b['x'] for row,b in cats),max(b['x'] for row,b in cats)],idle_samples=sum(b['animation']==1 and b['vx']==0 for row,b in cats),engine_frames=end['engine']-before['engine'],clock_ticks=elapsed(before['phase'],end['phase']),sample_count=len(rows),start=[before['x'],before['z']],end=[end['x'],end['z']])
  assert all(row['scene']==before['scene'] for row in rows)
  if a.case=='control':assert rep['near_samples']>0 and rep['x_range'][1]>520
  else:
   assert rep['peak_cat']==1 and rep['near_samples']==0 and all(b['collision']==0x89 and 488<=b['x']<=552 and b['z']==392 for row,b in cats)
   assert rep['min_distance']>=16,rep
   if a.case=='blocked':assert rep['x_range'][1]<520 and rep['idle_samples']>0 and any(b['vx']<0 and b['facing']==32768 for row,b in cats)
   if a.case=='patrol':assert rep['x_range']==[488,552] and any(b['vx']>0 and b['facing']==0 for row,b in cats) and any(b['vx']<0 and b['facing']==32768 for row,b in cats)
   if a.case=='approach':assert end['z']>392 and end['x']>574,'detour did not cross garden'
  if a.case in ('control','blocked','patrol'):assert rep['engine_frames']==600 and rep['clock_ticks']==600
  rep['ok']=True
 except Exception as e:rep['error']=repr(e)
 finally:
  if r.s:r.s.stop()
  rep['status']='passed' if rep['ok'] else 'failed';(a.out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
 print(json.dumps(rep,indent=2),flush=True);return 0 if rep['ok'] else 1
if __name__=='__main__':raise SystemExit(main())
