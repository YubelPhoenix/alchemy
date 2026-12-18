#!/usr/bin/env python3
"""Read-only per-emulated-frame diagnostics for detached staged ambient runtime.
Seeded cartridge fixture, no live writes. Offsets pinned to PaletteFade and
R395 AshfallPalettePrep layout. --disabled is an explicit no-clock control.
Palette invariance is a narrow hardware observation, not visual acceptance.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from ashfall_runner import Run
from lighting_clock_trace import phase, elapsed


def digest(data):
    return hashlib.sha256(data).hexdigest()


def hardware_banks(data):
    if len(data) != 1024:
        raise ValueError('full BG/OBJ palette RAM required')
    return {name: digest(data[lo:hi]) for name, lo, hi in (
        ('ambient_bg', 0, 448), ('reserved_bg', 448, 512),
        ('actor_obj', 512, 960), ('reserved_obj', 960, 1024))}


def summarize(rows, disabled=False):
    if len(rows) < 2 or any(b['emulated'] != a['emulated']+1 for a,b in zip(rows,rows[1:])):
        raise ValueError('nonconsecutive samples')
    misses=[]
    for a,b in zip(rows,rows[1:]):
        df=b['engine']-a['engine']
        if df!=1:
            misses.append({'before': a, 'after': b, 'engine_delta':df})
    engine=rows[-1]['engine']-rows[0]['engine']
    clock=None if disabled else elapsed(rows[0]['phase'],rows[-1]['phase'])
    banks={k:len({r['palette'][k] for r in rows}) for k in rows[0]['palette']}
    return dict(emulated_frames=len(rows)-1,engine_frames=engine,clock_ticks=clock,
                misses=misses,palette_distinct_samples=banks,
                threshold_pass=not misses and (disabled or clock==engine))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base','out'): p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--disabled',action='store_true');p.add_argument('--frames',type=int,default=600)
    p.add_argument('--scenario',default='bilibin-testimony-after')
    a=p.parse_args();assert 1<=a.frames<=10800
    sc=json.loads((Path(__file__).parent/'scenarios'/f'{a.scenario}.json').read_text());sc['steps']=[];sc['name']='lighting-frame-profile-'+a.scenario
    a.out.mkdir(parents=True,exist_ok=False)
    r=Run(sc,a.rom,a.elf,'.',a.out,a.base,'headless');r.s=None
    rows=[];result=r.rep
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i in range(a.frames+1):
            state=r.snap([0x104,0x106]);assert state['scene']==r.scene_id(sc['start']['scene'])
            ptr=int.from_bytes(r.g.read(r.sym['gPaletteFadeWork'],4),'little')
            size=0x2a04+(0 if a.disabled else 1356)
            assert 0x02000000<=ptr<=0x02040000-size,hex(ptr)
            raw=r.g.read(ptr+0x2a00,4)
            prep=None if a.disabled else dict(zip(('grade','cursor','policy'),struct.unpack('<III',r.g.read(ptr+0x2a04+1344,12))))
            if prep is not None:
                # A freshly zeroed workspace is valid until the first grade change.
                assert (prep == dict(grade=0,cursor=0,policy=0) or
                        (prep['policy'] in (1,2,3,4) and prep['cursor']<=224)),prep
            clock=None if a.disabled else phase(int.from_bytes(r.g.read(r.sym['gSaveBlock']+8,4),'little'))
            rows.append(dict(emulated=i,engine=int.from_bytes(r.g.read(r.sym['gPlayTimeFrames'],4),'little'),phase=clock,duration=raw[1],step=raw[2],prep=prep,flags=state['flags'],palette=hardware_banks(r.g.read(0x05000000,1024))))
            if i<a.frames:r.s.run(1)
        result.update(summarize(rows,a.disabled));result['ok']=result['threshold_pass']
        r.shot('final')
    except Exception as e:result['error']=repr(e)
    finally:
        if r.s:r.s.stop()
        result['status']='passed' if result['ok'] else 'failed'
        (a.out/'frames.json').write_text(json.dumps(rows,indent=2))
        r.write_report()
    print(json.dumps({k:result.get(k) for k in ('status','error','emulated_frames','engine_frames','clock_ticks','misses','palette_distinct_samples','threshold_pass')}),flush=True)
    return 0 if result['ok'] else 1

if __name__=='__main__':raise SystemExit(main())
