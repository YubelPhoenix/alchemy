#!/usr/bin/env python3
"""Byte-exact older cartridge fixture Continue; never restamp or edit the input.
This tests one older same-stamp fixture, not corrupted saves or cross-build migration.
"""
import argparse,hashlib,json,struct
from pathlib import Path
from ashfall_runner import Run
import save_patch as sp

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('rom','elf','base-save','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--scene',required=True);a=p.parse_args()
    if a.out.exists():p.error('fresh output directory required')
    b=sp.Sav(a.base_save.read_bytes()).buffer(0)
    r=Run({'name':'prior-older-save','start':{'mode':'existing-save','scene':a.scene,
             'boot_inputs':['START','START']+['A']*30}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
    d=dict(source_sha256=hashlib.sha256(a.base_save.read_bytes()).hexdigest(),rom_sha256=r.rep['rom_sha256'],elf_sha256=r.rep['elf_sha256'],source_scene=sp.sb_get(b,'sceneId'),source_position=[sp.sb_get(b,'x')/65536,sp.sb_get(b,'z')/65536],source_stamp=struct.unpack_from('<I',b,sp.SAVEBLOCK_OFF)[0],candidate_stamp=sp.rom_build_stamp(a.rom.read_bytes(),r.sym['Resource_BuildStamp']),ok=False,mode=__doc__)
    try:
        assert r.scene_id(a.scene)==d['source_scene']
        r.make_save();r.start_session(r.save);r.continue_game();r.s.run(60);m=r.snap();r.s.shot(a.out/'continued.png')
        d['continued']=m;d['same_position']=[m['x'],m['z']]==d['source_position'];d['ok']=m['scene']==d['source_scene'] and d['same_position']
    except Exception as e:
        d['error']=repr(e)
        if hasattr(r,'s'):
            try:r.s.shot(a.out/'failure.png')
            except Exception:pass
    finally:
        if hasattr(r,'s'):r.s.stop()
        (a.out/'audit.json').write_text(json.dumps(d,indent=2,default=str)+'\n')
    print(json.dumps(d,indent=2,default=str));assert hashlib.sha256(a.base_save.read_bytes()).hexdigest()==d['source_sha256'];return int(not d['ok'])
if __name__=='__main__':raise SystemExit(main())
