#!/usr/bin/env python3
"""Compare authored default collision to live VRAM/EWRAM in mGBA.
Diagnostic fixture only, no emulator memory writes, not a gameplay test.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
from ashfall_runner import Run
from naval_terrain import Terrain


def loaded_collision(lower,upper,shapes,x,z):
    index=((z//16)&63)*64+((x//16)&63)
    offset=((z//4)&3)*2+((x//8)&1)
    shift=(x//4&1)*4
    for layer,screen in ((1,upper),(0,lower)):
        v=(shapes[layer*2048+screen[index]*8+offset]>>shift)&15
        if v: return v
    return 7


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('rom','elf','base-save','out'): p.add_argument('--'+key,required=True,type=Path)
    a=p.parse_args()
    if a.out.exists(): p.error('new evidence directory required')
    r=Run({'name':'naval-terrain-readback','start':{'mode':'diagnostic','scene':'SceneId_WorldMap','entrance':21,'xz':[5352,2222],'flags':['0x90a','0x93e']}},a.rom,a.elf,Path('/tmp'),a.out,a.base_save,'headless')
    r.make_save();r.start_session(r.save)
    try:
        r.boot();r.s.run(60);boot=r.snap()
        if boot['scene']!=r.scene_id('SceneId_WorldMap') or abs(boot['x']-5352)>1 or abs(boot['z']-2222)>1:
            raise RuntimeError(f'unexpected diagnostic position: {boot}')
        r.s.shot(a.out/'coast.png')
        lower=r.g.read(0x06004000,4096);upper=r.g.read(0x06005000,4096);shapes=r.g.read(0x0202c000,4096)
        terrain=Terrain();counts=Counter();errors=[]
        for z in range(2096,2288,4):
            for x in range(5296,5488,4):
                expected=terrain.collision(x,z);actual=loaded_collision(lower,upper,shapes,x,z)
                counts[expected]+=1
                if expected!=actual:errors.append([x,z,expected,actual])
        result={'evidence':'diagnostic start; read-only loaded collision buffers, no sailing','samples':sum(counts.values()),'histogram':dict(counts),'mismatches':errors,'rom_sha256':r.rep['rom_sha256'],'elf_sha256':r.rep['elf_sha256'],'boot':boot,'ok':not errors}
        (a.out/'terrain-report.json').write_text(json.dumps(result,indent=2,default=str)+'\n')
        print(f"{result['samples']} samples, {len(errors)} mismatches")
        return int(bool(errors))
    finally:r.s.stop()

if __name__=='__main__': raise SystemExit(main())
