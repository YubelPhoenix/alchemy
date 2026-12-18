#!/usr/bin/env python3
"""Reconstruct R457's explicit diagnostic fixture from the original Pass247 save.
No acquired Djinn, natural route, stat changes, or live writes are implied.
"""
import argparse, hashlib, struct, json
from pathlib import Path
import save_patch as sp

ORIGINAL='9fb974a7b1891ac9fe9d32d63cf64753b096fa78f0f4067ae23d07a0639a59ae'

def seed(raw, ko=False):
    if hashlib.sha256(raw).hexdigest()!=ORIGINAL:raise ValueError('not the recorded Pass247 diagnostic base')
    s=sp.Sav(raw); b=s.buffer(0); u=sp.SAVEBLOCK_OFF+0x2c0
    if any(b[u+0xf8:u+0x120]):raise ValueError('unexpected starting Djinn')
    # Diagnostic held/set Mire. The summon probe separately assigns Blight and standby recovery.
    struct.pack_into('<I',b,u+0xf8,1); struct.pack_into('<I',b,u+0x108,1)
    b[u+0x118]=1;b[u+0x11c]=1
    for i in range(4):sp.flag_put(b,i,1)
    if ko:
        g=u+0x14c;struct.pack_into('<h',b,g+0x14,0);struct.pack_into('<h',b,g+0x38,0)
    s.store(0,b);return bytes(s.d)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('out',type=Path);p.add_argument('--ko',action='store_true');a=p.parse_args()
    if a.out.exists():p.error('refuse existing output')
    data=seed(a.base.read_bytes(),a.ko);a.out.write_bytes(data);print(json.dumps(dict(base_sha256=ORIGINAL,output_sha256=hashlib.sha256(data).hexdigest(),diagnostic=True,ko=a.ko)))
