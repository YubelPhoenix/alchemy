#!/usr/bin/env python3
"""Read exact native post-menu cartridge saves for two Ashfall boots.
No live writes, synthetic stat calculations or reward-acquisition claims.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import save_patch as sp

EXPECTED = {
    0x104: dict(attack=0, defense=4, agility=0, venus=20, mercury=10, mars=0, jupiter=0),
    0x105: dict(attack=0, defense=4, agility=10, venus=0, mercury=0, mars=0, jupiter=10),
}


def read(path, item):
    raw=Path(path).read_bytes(); b=sp.Sav(raw).buffer(0)
    u=b[sp.SAVEBLOCK_OFF+0x2c0:][:0x14c]
    inv=[v for v in struct.unpack_from('<15H',u,0xd8) if v]
    assert len(inv)==1 and inv[0]&0x1ff==item, inv
    atk,df,agi=struct.unpack_from('<HHH',u,0x3c)
    resist={name:struct.unpack_from('<h',u,0x4a+4*i)[0] for i,name in enumerate(('venus','mercury','mars','jupiter'))}
    return dict(sha256=hashlib.sha256(raw).hexdigest(),level=u[15],class_id=u[0x129],equipped=bool(inv[0]&0x200),attack=atk,defense=df,agility=agi,**resist)


def compare(on,off,item):
    a,b=read(on,item),read(off,item)
    assert a['equipped'] and not b['equipped']
    assert a['class_id']==b['class_id']==3 and a['level']==b['level']==35
    delta={k:a[k]-b[k] for k in EXPECTED[item]}
    assert delta==EXPECTED[item],delta
    return dict(equipped=a,removed=b,delta=delta)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('silt_on');p.add_argument('silt_off');p.add_argument('courier_on');p.add_argument('courier_off');a=p.parse_args()
    print(json.dumps(dict(silt=compare(a.silt_on,a.silt_off,0x104),courier=compare(a.courier_on,a.courier_off,0x105)),indent=2))
