#!/usr/bin/env python3
"""Seeded Observatory footprint control/candidate readback; native controller only."""
import argparse,json,struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase, elapsed

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('rom','elf','control-rom','control-elf','base','out'):p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--regression',action='store_true',help='Exact prior build already has native footprints');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False);results={}
    for name,rom,elf in [('control',a.control_rom,a.control_elf),('candidate',a.rom,a.elf),('stone-control',a.rom,a.elf)]:
        out=a.out/name;out.mkdir();sc={'name':'observatory-footprints-'+name,'start':{'mode':'diagnostic','scene':'SceneId_ObservatoryExterior','entrance':1,'xz':[296,280] if name=='stone-control' else [296,520],'flags':[]},'steps':[]}
        r=Run(sc,rom,elf,'.',out,a.base,'headless');r.s=None
        rows=[];rep=r.rep;rep.update(ok=False)
        def ptr(addr):return int.from_bytes(r.g.read(addr,4),'little')
        def observe(label):
            st=r.snap();grid=ptr(r.sym['gMapGridWork']);pool=ptr(r.sym['gActors']);raw=r.g.read(pool,64*0x70);active=[]
            for i in range(64):
                b=raw[i*0x70:(i+1)*0x70]
                if not int.from_bytes(b[:4],'little') or not b[0x23]&2:continue
                x,y,z=struct.unpack_from('<iii',b,8);active.append([x/65536,y/65536,z/65536])
            row=dict(label=label,x=st['x'],z=st['z'],scene=st['scene'],footprint_enabled=r.g.read(grid+0x17,1)[0],footprints=active,engine=ptr(r.sym['gPlayTimeFrames']),phase=phase(ptr(r.sym['gSaveBlock']+8)))
            rows.append(row);return row
        try:
            r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
            before=observe('before');assert before['scene']==r.scene_id(sc['start']['scene']);r.shot('before')
            for i in range(6):
                r.s.hold(['LEFT'],8);observe('walk-'+str(i))
            r.shot('walking');walk=observe('walking');r.s.run(8);r.shot('after-walk');after=observe('after-walk')
            r.s.run(150);end=observe('expired');r.shot('expired');r.s.run(600);held=observe('held');assert before['x']-walk['x']>=24,'movement too short';assert all(s['scene']==before['scene'] for s in rows)
            assert not end['footprints'],'footprints persist beyond native expiry'
            peak=max(len(s['footprints']) for s in rows);rep.update(peak_footprints=peak,engine_idle_frames=end['engine']-after['engine'],walk_distance=before['x']-walk['x']);assert (peak>0 if name=='candidate' or (a.regression and name=='control') else peak==0),f'unexpected footprint count {peak}'
            assert end['engine']-after['engine']==150,'expiry timing gate'
            rep.update(held_engine_frames=held['engine']-end['engine'],held_clock_ticks=elapsed(end['phase'],held['phase']))
            assert rep['held_engine_frames']==600 and rep['held_clock_ticks']==600,'held engine/clock timing gate'
            if name=='stone-control':assert not any(x['footprint_enabled'] for x in rows),'non-sand gate enabled'
            if name=='candidate' or (a.regression and name=='control'):
                mask=[int(v.strip().rstrip('UL,'),16) for v in (Path(__file__).resolve().parents[3]/'games/tbs/src/scene/observatory_footprint_sand.inc').read_text().splitlines() if v.strip().startswith('0x')]
                assert all(0<=int(z)//16<len(mask) and mask[int(z)//16]&(1<<(int(x)//16)) for row in rows for x,y,z in row['footprints']),'footprint outside approved source mask'
            rep['ok']=True
        except Exception as exc:rep['error']=repr(exc)
        finally:
            if r.s:r.s.stop()
            rep['status']='passed' if rep['ok'] else 'failed';(out/'trace.json').write_text(json.dumps(rows,indent=2));r.write_report()
        results[name]={k:rep.get(k) for k in ('ok','error','peak_footprints','engine_idle_frames','held_engine_frames','held_clock_ticks','walk_distance','rom_sha256','elf_sha256')};print(name,json.dumps(results[name]),flush=True)
    assert results['control']['walk_distance']==results['candidate']['walk_distance'],'movement regression'
    (a.out/'summary.json').write_text(json.dumps(results,indent=2));return 0 if all(x['ok'] for x in results.values()) else 1
if __name__=='__main__':raise SystemExit(main())
