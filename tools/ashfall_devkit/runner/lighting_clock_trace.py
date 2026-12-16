#!/usr/bin/env python3
"""Seeded native clock diagnostics, then ordinary input and read-only bus reads.
No clock acceleration or live memory writes. The seed is a cartridge fixture,
not natural campaign evidence. Run against a feature-enabled English ROM.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp

TAG = 0xad4c0000
MASK = 0x1ffff
CYCLE = 108000


def phase(word):
    assert word & ~MASK == TAG and word & MASK < CYCLE, hex(word)
    return word & MASK


def elapsed(a, b):
    return (b-a) % CYCLE


def main():
    ap = argparse.ArgumentParser()
    for arg in ('rom', 'elf', 'base', 'out'):
        ap.add_argument('--'+arg, required=True)
    ap.add_argument('--plateau', action='store_true', help='Original R420 easing-plateau control; test timing without requiring a quantized color change')
    args = ap.parse_args()
    root = Path(__file__).resolve().parent
    dest = Path(args.out).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    # These are already existing scenario entry points, not newly invented coordinates.
    cases = [('alderwatch', 'alderwatch-doors-roundtrip', 69800),
             ('bilibin', 'bilibin-testimony-after', 75200),
             ('veylan', 'veylan-lodging-roundtrip', 10400)]
    if not args.plateau:
        # Mid-ease grades, where the 5-bit palette must actually change.
        cases = [('alderwatch', 'alderwatch-doors-roundtrip', 67000),
                 ('bilibin', 'bilibin-testimony-after', 72700),
                 ('veylan', 'veylan-lodging-roundtrip', 2700)]
    reports = []
    for name, scenario, initial in cases:
        sc = json.loads((root/'scenarios'/f'{scenario}.json').read_text())
        sc['name'] = 'clock-'+name
        sc['steps'] = []
        folder = dest/name
        folder.mkdir(exist_ok=True)
        sav = sp.Sav(Path(args.base).read_bytes()); buf = sav.buffer(0)
        struct.pack_into('<I', buf, sp.SAVEBLOCK_OFF+8, TAG|initial)
        sav.store(0, buf)
        seed = folder/'seed.sav'; seed.write_bytes(sav.d)
        run = Run(sc, args.rom, args.elf, '.', folder, seed, 'headless')
        run.s = None
        rep = run.rep
        rep.update(seed_phase=initial, observations=[], ok=False)
        def read():
            return phase(int.from_bytes(run.g.read(run.sym['gSaveBlock']+8,4),'little'))
        def observe(label):
            p = read()
            state = run.snap([0x106])
            assert state['scene'] == run.scene_id(sc['start']['scene']), state
            rgb = run.g.read(0x05000000,448)
            run.shot(label)
            rep['observations'].append(dict(label=label,phase=p,frame=state['frame'],menu=state['flags'],palette_sha256=hashlib.sha256(rgb).hexdigest()))
            run.write_report()
            return p,rgb
        try:
            run.make_save(); run.start_session(run.save); run.boot()
            a, pa = observe('before')
            run.s.run(600)
            b, pb = observe('after-600-frames')
            native_frames = rep["observations"][-1]["frame"] - rep["observations"][-2]["frame"]
            assert 590 <= native_frames <= 600 and elapsed(a,b)==native_frames, (a,b,native_frames)
            if not args.plateau:
                assert pa != pb, 'native BG palette did not change across mid-transition threshold'
            run.s.press('START',wait=1.5)
            c,_=observe('pause-start')
            assert run.flag(0x106), 'pause menu did not open'
            run.s.run(600)
            d,_=observe('pause-after-600-frames')
            assert c==d, (c,d)
            run.s.press('B',wait=1.5)
            e,_=observe('resumed')
            run.s.run(120)
            f,_=observe('resumed-after-120')
            native_frames = rep["observations"][-1]["frame"] - rep["observations"][-2]["frame"]
            assert 115 <= native_frames <= 120 and elapsed(e,f)==native_frames, (e,f,native_frames)
            if name=='alderwatch':
                run.step(0,{'native_save':{}})
                buf=sp.Sav(run.saved.read_bytes()).buffer(0)
                saved=phase(struct.unpack_from('<I',buf,sp.SAVEBLOCK_OFF+8)[0])
                assert elapsed(f,saved)<180, (f,saved)
                run.step(1,{'reload':True})
                loaded,_=observe('native-continue')
                assert elapsed(saved,loaded)<300, (saved,loaded)
                rep['save_phase']=saved;rep['continue_phase']=loaded
            rep['ok']=True
        except Exception as exc:
            rep['error']=repr(exc)
        finally:
            rep['status']='passed' if rep['ok'] else 'failed'
            run.write_report()
            if run.s:run.s.stop()
        reports.append(dict(case=name,ok=rep['ok'],error=rep.get('error'),observations=rep['observations'],save_phase=rep.get('save_phase'),continue_phase=rep.get('continue_phase')))
        print(json.dumps(reports[-1]),flush=True)
    # Reuse the established Port Veylan door route in both full day and full
    # night. The clock must survive the transition, but the lodging palette
    # must be identical. No live state changes or bypass of the entrance.
    route = json.loads((root/'scenarios/veylan-lodging-roundtrip.json').read_text())
    route['steps'] = route['steps'][:10]
    palettes = {}
    for label, initial in [('day',30000),('night',90000)]:
        name='veylan-lodging-'+label
        folder=dest/name;folder.mkdir(exist_ok=True)
        sav=sp.Sav(Path(args.base).read_bytes());buf=sav.buffer(0)
        struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|initial)
        sav.store(0,buf);seed=folder/'seed.sav';seed.write_bytes(sav.d)
        route['name']=name
        run=Run(route,args.rom,args.elf,'.',folder,seed,'headless');run.s=None
        rep=run.rep;rep.update(seed_phase=initial,ok=False)
        try:
            run.make_save();run.start_session(run.save);run.boot()
            start=phase(int.from_bytes(run.g.read(run.sym['gSaveBlock']+8,4),'little'))
            run.shot('exterior')
            for i,step in enumerate(route['steps']):run.step(i,step)
            assert run.snap()['scene']==run.scene_id('SceneId_NorthroadVeylanLodging')
            end=phase(int.from_bytes(run.g.read(run.sym['gSaveBlock']+8,4),'little'))
            assert 0<elapsed(start,end)<5400,(start,end)
            run.s.run(60)
            palette=run.g.read(0x05000000,448)
            palettes[label]=palette
            rep.update(ok=True,entry_phase=start,interior_phase=end,palette_sha256=hashlib.sha256(palette).hexdigest())
            run.shot('interior')
        except Exception as exc:rep['error']=repr(exc)
        finally:
            rep['status']='passed' if rep['ok'] else 'failed';run.write_report()
            if run.s:run.s.stop()
        reports.append(dict(case=name,ok=rep['ok'],error=rep.get('error'),entry_phase=rep.get('entry_phase'),interior_phase=rep.get('interior_phase'),palette_sha256=rep.get('palette_sha256')))
        print(json.dumps(reports[-1]),flush=True)
    identical=len(palettes)==2 and palettes['day']==palettes['night']
    reports.append(dict(case='lodging-palette-day-night-control',ok=identical))
    print(json.dumps(reports[-1]),flush=True)
    (dest/'summary.json').write_text(json.dumps(reports,indent=2))
    return 0 if all(r['ok'] for r in reports) else 1

if __name__=='__main__':raise SystemExit(main())
