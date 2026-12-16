#!/usr/bin/env python3
"""Read-only native Heart campaign entry and linked sequencer loop diagnostic.

Uses the historical ordinary-input Suhalla approach on a copied fixture.
No audible mix or representative balance claims; no writes after boot.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from ashfall_runner import Run
from battle_readback import read_battle_snapshot

HERE=Path(__file__).resolve().parent

def trace(rom,elf,base,out):
    sc=json.loads((HERE/'scenarios/pass392/heart-suhalla-entry.json').read_text())
    sc['name']='heart-native-sequencer'
    # The retained historical route includes native checkpoints; not needed here.
    sc['steps']=[s for s in sc['steps'] if 'checkpoint' not in s and 'battle_checkpoint' not in s]
    r=Run(sc,rom,elf,'.',out,base,'headless')
    r.rep.update(status='running',samples=[],wraps=[[] for _ in range(9)],
                 source_save_sha256=hashlib.sha256(Path(base).read_bytes()).hexdigest(),
                 trace_tool_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    r.s=None;r.write_report()
    try:
        r.make_save();r.start_session(r.save);r.boot()
        for i,s in enumerate(sc['steps']):r.step(i,s)
        b=read_battle_snapshot(r.g,r.sym)
        if not b['active'] or b['formation']!=393 or [e['enemy_id'] for e in b['enemies']]!=[177]:raise ValueError(f'wrong native formation: {b}')
        r.rep['initial_battle']=b;r.shot('heart-native-battle')
        begins=[r.sym[f'sound_ashfall_heart_track_{i}'] for i in range(9)]
        header=r.sym['sound_ashfall_heart'];ends=begins[1:]+[header]
        last=None;r.s._cmd('keys 0')
        for _ in range(800):
            r.s.run(12)
            g=r.g;g.halt()
            try:
                h,status,tracks,_,_,_,ticks=struct.unpack('<IIBBBBI',g.read(r.sym['gMPlayInfo_BGM'],16))
                song=g.read(r.sym['gCurrentBgm'],1)[0];vol=struct.unpack('<H',g.read(r.sym['gBgmVolume'],2))[0];pcm=g.read(r.sym['gSoundInfo']+6,1)[0]
                ptr=struct.unpack('<I',g.read(r.sym['gMPlayInfo_BGM']+0x2c,4))[0]
                if not 0x02000000<=ptr<=0x02040000-9*80:raise ValueError('bad native track storage')
                raw=g.read(ptr,9*80);cursors=[struct.unpack_from('<I',raw,i*80+0x40)[0] for i in range(9)]
            finally:g.resume()
            if song!=13 or h!=header or tracks<9 or status&0x80000000 or status&511!=511 or vol!=256 or pcm!=12:raise ValueError(f'wrong native audio state: {song,hex(h),hex(status),tracks,vol,pcm}')
            for i,c in enumerate(cursors):
                if not begins[i]<=c<ends[i]:raise ValueError(f'track {i} cursor out of bounds {hex(c)}')
                if last is not None and c<last[i]:r.rep['wraps'][i].append(ticks)
            last=cursors
            r.rep['samples'].append(dict(ticks=ticks,tracks=tracks,song=song,volume=vol,pcm=pcm,status=hex(status),cursor_offsets=[c-begins[i] for i,c in enumerate(cursors)]))
            if all(len(x)>=2 for x in r.rep['wraps']):break
        if not all(len(x)>=2 for x in r.rep['wraps']):raise ValueError('two native loop wraps per track not reached')
        r.shot('heart-loop-complete');r.rep.update(ok=True,status='passed')
    except Exception as e:r.rep.update(ok=False,status='failed',error=repr(e))
    finally:
        r.write_report()
        if r.s:r.s.stop()
    return r.rep

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,required=True)
    a=p.parse_args();r=trace(a.rom,a.elf,a.base_save,a.out);print(json.dumps({k:r.get(k) for k in ('status','error','wraps','initial_battle')}));raise SystemExit(0 if r['ok'] else 1)
