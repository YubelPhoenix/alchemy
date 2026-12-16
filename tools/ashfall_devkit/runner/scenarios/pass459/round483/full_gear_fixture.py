#!/usr/bin/env python3
"""Synthetic four-hero, full-bag Survey diagnostic; never modifies player save.
Retain equipment from the existing endgame fixture and use one-slot Herbs for
all remaining slots. Remove Water of Life from the fixture only so there is
no existing stack into which the chest can place its reward.
"""
import argparse, hashlib, json, struct, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
import save_patch as sp
import endgame_fixture as ef

def make(rom, symbols, raw):
    s=sp.Sav(raw); b=s.buffer(0); sb=sp.SAVEBLOCK_OFF
    for i in range(8): sp.flag_put(b,i,int(i<4))
    b[sb+0x1f8:sb+0x200]=bytes([0,1,2,3,0,0,0,0])
    s.store(0,b)
    generated, manifest=ef.generate(rom,symbols,bytes(s.d),level=30,djinn=3,seed=457)
    s=sp.Sav(generated); b=s.buffer(0)
    for i in range(4):
        off=sb+0x2c0+i*0x14c+0xd8
        inv=list(struct.unpack_from('<15H',b,off)); kept=[v for v in inv if v and v&0x1ff!=0xbd]
        if len(kept)>=15: raise ValueError('no free diagnostic slot')
        full=[0xb4]+kept+[0xb4]*(14-len(kept))
        assert len(full)==15 and [v for v in inv if v&0x200]==[v for v in full if v&0x200]
        struct.pack_into('<15H',b,off,*full); manifest['party'][i]['inventory']=full
    sp.stamp_diagnostic_buffer(b,sp.rom_build_stamp(rom,symbols['Resource_BuildStamp']))
    s.store(0,b); out=bytes(s.d)
    manifest.update(classification='Synthetic four-member level 30 equipped full-bag diagnostic, not natural acquisition',source_sha256=hashlib.sha256(raw).hexdigest(),output_sha256=hashlib.sha256(out).hexdigest())
    return out,manifest

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('rom','elf','base','out'): p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args(); assert not a.out.exists()
    symbols={x[2]:int(x[0],16) for line in subprocess.check_output(['nm',str(a.elf)],text=True).splitlines() if len(x:=line.split())==3}
    data,report=make(a.rom.read_bytes(),symbols,a.base.read_bytes());a.out.write_bytes(data);a.out.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
