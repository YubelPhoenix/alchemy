#!/usr/bin/env python3
"""Read-only native capital garden glimmer diagnostic; copied seeds, ordinary input."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed,TAG
import save_patch as sp

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for arg in ('rom','elf','control-rom','control-elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
 p.add_argument("--case",choices=("control","day","night","far"));p.add_argument('--envelope',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);results={}
 for name,rom,elf,initial in [('control',a.control_rom,a.control_elf,90000),('day',a.rom,a.elf,30000),('night',a.rom,a.elf,90000),('far',a.rom,a.elf,90000)]:
  if a.case and a.case!=name:continue
  out=a.out/name;out.mkdir();sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|initial);sav.store(0,buf);seed=out/'seed.sav';seed.write_bytes(sav.d)
  sc={'name':'capital-fireflies-'+name,'start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth','entrance':1,'xz':[280,328] if name=='far' else [552,376],'flags':['0x96f','0x89f']},'steps':[]};r=Run(sc,rom,elf,'.',out,seed,'headless');r.s=None;rep=r.rep;rows=[];rep['ok']=False
  def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
  def ram(addr,n):return 0x02000000<=addr and addr+n<=0x02040000 or 0x03000000<=addr and addr+n<=0x03008000
  def observe(label):
   st=r.snap();pool=ptr(r.sym['gActors']);assert ram(pool,64*0x70);raw=r.g.read(pool,64*0x70);glimmers=[]
   for i in range(64):
    b=raw[i*0x70:(i+1)*0x70]
    if not int.from_bytes(b[:4],'little'):continue
    sp=struct.unpack_from('<I',b,0x50)[0]
    if not ram(sp,0x38):continue
    entry=ptr(sp+0x28)
    if not ram(entry,0x18):continue
    if int.from_bytes(r.g.read(entry,2),'little')!=285:continue
    x,y,z=struct.unpack_from('<iii',b,8);sx,sy=struct.unpack_from('<ii',b,0x18);animation=r.g.read(entry,0x18);glimmers.append(dict(slot=i,x=x/65536,y=y/65536,z=z/65536,collision=b[0x59],scale=[sx,sy],frame=animation[0x16],animation=r.g.read(sp+0x24,1)[0]))
   row=dict(label=label,frame=r.s.frames,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)),scene=st['scene'],x=st['x'],z=st['z'],glimmers=glimmers);rows.append(row);return row
  try:
   r.make_save();r.start_session(r.save);r.boot();r.s.run(60);before=observe('before');r.shot('before');assert before['scene']==r.scene_id('SceneId_NorthroadCaerVareth')
   stride=4 if name=="far" else 1
   for i in range(0,600,stride):
    r.s.run(stride);observe('hold-%03d'%i)
    if i<128 and name!="far":r.shot('hold-%03d'%i)
   start=before;end=observe('perf-after');r.shot('perf-after')
   r.s.press('START',wait=1.5);menu=observe('menu');assert r.flag(0x106),'menu did not open';r.s.run(120);paused=observe('menu-held');r.s.press('B',wait=1.5);resumed=observe('resumed');assert not r.flag(0x106),'menu not closed'
   peak=max(len(s['glimmers']) for s in rows);rep.update(peak_glimmers=peak,positive_samples=sum(bool(s['glimmers']) for s in rows),held_engine_frames=end['engine']-start['engine'],held_clock_ticks=elapsed(start['phase'],end['phase']),menu_clock_ticks=elapsed(menu['phase'],paused['phase']))
   expect_glimmer=(name=='night')
   assert peak==int(expect_glimmer),f'unexpected peak {peak}';assert all(not m['collision'] for s in rows for m in s['glimmers']);assert all(s['scene']==before['scene'] and s['x']==before['x'] and s['z']==before['z'] for s in rows);assert rep['held_engine_frames']==600 and rep['held_clock_ticks']==600 and rep['menu_clock_ticks']==0
   if expect_glimmer:
    xs=[b['x'] for row in rows for b in row['glimmers']];assert max(xs)-min(xs)>=16 and any(not row['glimmers'] for row in rows),'anchor cycling/expiry not observed';rep['anchor_span']=max(xs)-min(xs)
    if a.envelope:
     scales=sorted({tuple(b['scale']) for row in rows for b in row['glimmers']});rep['scales']=scales;assert scales==[(8192,8192),(16384,16384),(24576,24576),(32768,32768)],scales;assert all(b['animation']==1 for row in rows for b in row['glimmers'])
   rep['ok']=True
  except Exception as e:rep['error']=repr(e)
  finally:
   if r.s:r.s.stop()
   rep['status']='passed' if rep['ok'] else 'failed';(out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
  results[name]={k:rep.get(k) for k in ('ok','error','peak_glimmers','anchor_span','positive_samples','held_engine_frames','held_clock_ticks','menu_clock_ticks','rom_sha256','elf_sha256')};print(name,json.dumps(results[name]),flush=True)
 (a.out/'summary.json').write_text(json.dumps(results,indent=2));return 0 if all(x['ok'] for x in results.values()) else 1
if __name__=='__main__':raise SystemExit(main())
