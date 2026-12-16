#!/usr/bin/env python3
"""Seeded day/night pairs; real field/battle palette reads and controller input.
No live writes, no natural campaign or full-cycle acceptance claim.
"""
import argparse, hashlib, json, struct
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp

def main():
    p=argparse.ArgumentParser()
    for arg in ('rom','elf','base','out'): p.add_argument('--'+arg,required=True)
    a=p.parse_args(); dest=Path(a.out).resolve();dest.mkdir(parents=True,exist_ok=True)
    root=Path(__file__).resolve().parent/'scenarios'
    cases=[('gaol','gaol-ward-permanent-release',False),('sanctum','pass459-sanctum-guardian-entry',True)]
    results=[]
    for name,file,battle in cases:
        data={}
        for label,initial in [('day',30000),('night',90000)]:
            sc=json.loads((root/(file+'.json')).read_text());sc['name']=name+'-'+label
            folder=dest/sc['name'];folder.mkdir(exist_ok=True)
            sav=sp.Sav(Path(a.base).read_bytes());buf=sav.buffer(0)
            struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,0xad4c0000|initial)
            sav.store(0,buf);seed=folder/'seed.sav';seed.write_bytes(sav.d)
            run=Run(sc,a.rom,a.elf,'.',folder,seed,'headless');run.s=None
            rep=run.rep;rep.update(ok=False,seed_phase=initial)
            try:
                run.make_save();run.start_session(run.save);run.boot()
                assert run.snap()['scene']==run.scene_id(sc['start']['scene'])
                run.s.run(60)
                palette=run.g.read(0x05000000,448)
                rep['field_palette_sha256']=hashlib.sha256(palette).hexdigest()
                run.shot('field')
                if battle:
                    for i,step in enumerate(sc['steps']): run.step(i,step)
                    assert run.snap()['scene']==510
                    # BG palettes 6–13 contain the battle environment; exclude UI and OBJ.
                    bp=run.g.read(0x05000000+6*32,8*32)
                    rep['battle_palette_sha256']=hashlib.sha256(bp).hexdigest()
                data[label]=dict(field=rep['field_palette_sha256'],battle=rep.get('battle_palette_sha256'))
                rep['ok']=True
            except Exception as exc:rep['error']=repr(exc)
            finally:
                rep['status']='passed' if rep['ok'] else 'failed';run.write_report()
                if run.s:run.s.stop()
            row=dict(case=sc['name'],ok=rep['ok'],error=rep.get('error'),palettes=data.get(label));results.append(row);print(json.dumps(row),flush=True)
        identical=len(data)==2 and data['day']==data['night'];row=dict(case=name+'-identical',ok=identical);results.append(row);print(json.dumps(row),flush=True)
    (dest/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
    return 0 if all(r['ok'] for r in results) else 1
if __name__=='__main__':raise SystemExit(main())
