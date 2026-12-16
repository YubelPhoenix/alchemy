#!/usr/bin/env python3
"""Read exact native cartridge saves; compare *recalculated* equipped and removed gear.
No writes to save files. Usage: script vest-on vest-off circlet-on circlet-off.
"""
import argparse, json, struct, hashlib
from pathlib import Path
import save_patch as sp

def read(path, unit, item):
    raw=Path(path).read_bytes();b=sp.Sav(raw).buffer(0)
    off=sp.SAVEBLOCK_OFF+0x2c0+unit*0x14c;u=b[off:off+0x14c]
    inv=struct.unpack_from('<15H',u,0xd8);found=[n for n in inv if n&0x1ff==item];assert len(found)==1
    power,resist=struct.unpack_from('<2h',u,0x54)
    return dict(sha256=hashlib.sha256(raw).hexdigest(),unit=unit,level=u[15],class_id=u[0x129],equipped=bool(found[0]&0x200),pp_max=struct.unpack_from('<h',u,0x36)[0],defense=struct.unpack_from('<H',u,0x3e)[0],attack=struct.unpack_from('<H',u,0x3c)[0],jupiter_power=power,jupiter_resistance=resist)

def compare(on,off,unit,item,expected):
    a,b=read(on,unit,item),read(off,unit,item)
    assert a['equipped'] and not b['equipped'] and a['class_id']==b['class_id'] and a['level']==b['level']
    delta={k:a[k]-b[k] for k in ('pp_max','defense','attack','jupiter_power','jupiter_resistance')}
    assert delta==expected,(a,b,delta,expected)
    return dict(equipped=a,removed=b,delta=delta)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('vest_on');p.add_argument('vest_off');p.add_argument('circlet_on');p.add_argument('circlet_off');a=p.parse_args()
    print(json.dumps(dict(warded_vest=compare(a.vest_on,a.vest_off,0,0xfd,dict(pp_max=7,defense=6,attack=0,jupiter_power=0,jupiter_resistance=10)),astral_circlet=compare(a.circlet_on,a.circlet_off,2,0xac,dict(pp_max=19,defense=26,attack=0,jupiter_power=15,jupiter_resistance=0))),indent=2))
