#!/usr/bin/env python3
"""Native capital-only emissive candidate/control comparison; seeded diagnostic.
Ordinary controller boot/menu/save, read-only per-frame palette and engine counters.
Does not certify other regions or authorize shared renderer integration.
"""
import argparse, json, struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import TAG, phase, elapsed
from lighting_frame_profile import hardware_banks, summarize
import save_patch as sp


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('rom','elf','control-rom','control-elf','base','out'):
        p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--light-spill',action='store_true',help='verify R430 local wall light, R429 emissive control')
    p.add_argument('--dawn-phase',type=int,default=2700)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    sc0={'name':'capital-emissive','start':{'mode':'diagnostic','scene':'SceneId_NorthroadCaerVareth','entrance':1,'xz':[280,328],'flags':['0x96f','0x89f']},'steps':[]}
    reports={}
    for label,initial,control in [('control-day',30000,True),('control-night',90000,True),('day',30000,False),('night',90000,False),('dusk',72700,False),('dawn',a.dawn_phase,False)]:
        folder=a.out/label;folder.mkdir();sc=dict(sc0,name='capital-'+label)
        sav=sp.Sav(a.base.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|initial);sav.store(0,buf)
        seed=folder/'seed.sav';seed.write_bytes(sav.d)
        r=Run(sc,a.control_rom if control else a.rom,a.control_elf if control else a.elf,'.',folder,seed,'headless');r.s=None
        rows=[];rep=r.rep;rep.update(ok=False,seed_phase=initial,control=control)
        def clock():return phase(int.from_bytes(r.g.read(r.sym['gSaveBlock']+8,4),'little'))
        try:
            r.make_save();r.start_session(r.save);r.boot();r.s.run(60)
            assert r.snap()['scene']==r.scene_id(sc['start']['scene'])
            r.shot('before')
            for i in range(601):
                pal=r.g.read(0x05000000,1024)
                rows.append(dict(emulated=i,engine=int.from_bytes(r.g.read(r.sym['gPlayTimeFrames'],4),'little'),phase=clock(),palette=hardware_banks(pal),slot191=int.from_bytes(pal[382:384],'little'),spill_slots=list(struct.unpack_from('<3H',pal,410))))
                if i<600:r.s.run(1)
            rep.update(summarize(rows));rep['slots']=sorted({x['slot191'] for x in rows});rep['spill_slots']=[sorted({x['spill_slots'][i] for x in rows}) for i in range(3)];r.shot('after')
            assert rep['threshold_pass'], 'strict 600-frame gate'
            if not control:
                assert rep['palette_distinct_samples']['actor_obj']==rep['palette_distinct_samples']['reserved_obj']==rep['palette_distinct_samples']['reserved_bg']==1,'ownership bank changed'
                if label=='day':assert rep['slots']==[0x1ccA],rep['slots'] # (80,48,56) RGB555
                if label=='night':assert rep['slots']==[0x2f3f],rep['slots']
                if label in ('dusk','dawn'):assert len(rep['slots'])>1,'no informative emissive transition'
                if a.light_spill:
                    from atmosphereforge import rgb555, local_light_color
                    colors=[rgb555(c) for c in [(184,192,200),(168,168,168),(200,216,216)]]
                    if label in ('day','night'):
                        assert rep['spill_slots']==[[local_light_color(c,0 if label=='day' else 256)] for c in colors],rep['spill_slots']
                    else:assert all(len(x)>1 for x in rep['spill_slots']),'no informative spill transition'
                if label in ('dusk','dawn','night'):
                    r.s.press('START',wait=1.5); assert r.flag(0x106),'menu failed';c=clock();r.s.run(120);assert c==clock(),'menu clock advanced';r.s.press('B',wait=1.5);assert not r.flag(0x106),'menu did not close';rep['menu_pause']=True
                if label=='night':
                    r.step(0,{'native_save':{}});saved=phase(struct.unpack_from('<I',sp.Sav(r.saved.read_bytes()).buffer(0),sp.SAVEBLOCK_OFF+8)[0]);r.step(1,{'reload':True});assert elapsed(saved,clock())<300;assert int.from_bytes(r.g.read(0x05000000+382,2),'little')==0x2f3f;rep['save_continue']=True;r.shot('continue')
            rep['ok']=True
        except Exception as exc:rep['error']=repr(exc)
        finally:
            if r.s:r.s.stop()
            rep['status']='passed' if rep['ok'] else 'failed';(folder/'frames.json').write_text(json.dumps(rows,indent=2));r.write_report()
        reports[label]={k:rep.get(k) for k in ('ok','error','engine_frames','clock_ticks','palette_distinct_samples','slots','spill_slots','menu_pause','save_continue','rom_sha256','elf_sha256')};print(label,json.dumps(reports[label]),flush=True)
    (a.out/'summary.json').write_text(json.dumps(reports,indent=2));return 0 if all(r['ok'] for r in reports.values()) else 1
if __name__=='__main__':raise SystemExit(main())
