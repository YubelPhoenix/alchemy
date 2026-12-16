#!/usr/bin/env python3
"""Seeded native Particleforge dust: compare actual actor animation IDs, motion, expiry and timing."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase,elapsed

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('rom','elf','control-rom','control-elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument("--regression",action="store_true",help="Prior build already has dust");a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);results={}
    for name,rom,elf in [('control',a.control_rom,a.control_elf),('candidate',a.rom,a.elf),('stone-control',a.rom,a.elf)]:
        out=a.out/name;out.mkdir();sc={'name':'observatory-dust-'+name,'start':{'mode':'diagnostic','scene':'SceneId_ObservatoryExterior','entrance':1,'xz':[296,280] if name=='stone-control' else [296,520],'flags':[]},'steps':[]}
        r=Run(sc,rom,elf,'.',out,a.base,'headless');r.s=None;rows=[];rep=r.rep;rep.update(ok=False)
        def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
        def inram(addr,n):return 0x02000000<=addr and addr+n<=0x02040000 or 0x03000000<=addr and addr+n<=0x03008000
        def observe(label):
            st=r.snap();fw=ptr(r.sym['gFieldWork']);leader=ptr(fw+0x14);lb=r.g.read(leader,0x70); fb=r.g.read(fw,0xccc);grid=ptr(r.sym['gMapGridWork']);pool=ptr(r.sym['gActors']);raw=r.g.read(pool,64*0x70);dust=[];prints=[]
            for i in range(64):
                b=raw[i*0x70:(i+1)*0x70]
                if not int.from_bytes(b[:4],'little') or not b[0x23]&2:continue
                sp=struct.unpack_from('<I',b,0x50)[0]
                if not inram(sp,0x38):continue
                entry=ptr(sp+0x28)
                if not inram(entry,0x18):continue
                aid=int.from_bytes(r.g.read(entry,2),'little'); x,y,z=struct.unpack_from('<iii',b,8)
                d=dict(slot=i,x=x/65536,y=y/65536,z=z/65536,collision=b[0x59],animation=aid)
                if aid==222:dust.append(d)
                elif aid==25:prints.append(d)
            row=dict(label=label,frame=ptr(r.sym['gFrameCount']),lag=int.from_bytes(r.g.read(r.sym['gLagFramesShown'],2),'little'),velocity=list(struct.unpack_from('<iii',lb,0x24)),paused=lb[0x5b],busy=struct.unpack_from('<H',fb,0xcb6)[0],transition=struct.unpack_from('<H',fb,0x1c6)[0],message=struct.unpack_from('<I',fb,0x1f8)[0],mode=struct.unpack_from('<h',fb,0x19e)[0],free=sum(not int.from_bytes(raw[i*0x70:i*0x70+4],'little') for i in range(64)),x=st['x'],z=st['z'],scene=st['scene'],sand=r.g.read(grid+0x17,1)[0],dust=dust,footprints=prints,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)))
            rows.append(row);return row
        try:
            r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
            before=observe('before');r.shot('before');assert before['scene']==r.scene_id(sc['start']['scene'])
            for i in range(48):
                r.s.hold(['LEFT'],1);row=observe('walk-%02d'%i)
                r.shot('walk-%02d'%i)
            walk=observe('walk-end');r.shot('walk-end');r.s.run(40);end=observe('expired');r.shot('expired');r.s.run(600);held=observe('held')
            peak=max(len(s['dust']) for s in rows);rep.update(peak_dust=peak,dust_frames=sum(bool(s['dust']) for s in rows),walk_distance=before['x']-walk['x'],walk_engine_frames=walk['engine']-before['engine'],held_engine_frames=held['engine']-end['engine'],held_clock_ticks=elapsed(end['phase'],held['phase']),peak_footprints=max(len(s['footprints']) for s in rows))
            assert all(s['scene']==before['scene'] for s in rows);assert not end['dust'],'dust not expired';assert peak==(1 if name=='candidate' or (a.regression and name=='control') else 0),f'unexpected dust peak {peak}';assert all(not d['collision'] for s in rows for d in s['dust']);assert rep['walk_engine_frames']==48 and rep['held_engine_frames']==600 and rep['held_clock_ticks']==600,'timing gate'
            rep['ok']=True
        except Exception as exc:rep['error']=repr(exc)
        finally:
            if r.s:r.s.stop()
            rep['status']='passed' if rep['ok'] else 'failed';(out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
        results[name]={k:rep.get(k) for k in ('ok','error','peak_dust','dust_frames','peak_footprints','walk_distance','walk_engine_frames','held_engine_frames','held_clock_ticks','rom_sha256','elf_sha256')};print(name,json.dumps(results[name]),flush=True)
    (a.out/'summary.json').write_text(json.dumps(results,indent=2));assert results['control']['walk_distance']==results['candidate']['walk_distance'],'movement regression';return 0 if all(x['ok'] for x in results.values()) else 1
if __name__=='__main__':raise SystemExit(main())
