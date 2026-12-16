"""Reproduce the deliberately weakened offline fixture, never a natural party."""
import argparse
import struct
from pathlib import Path
import save_patch as sp
p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
s=sp.Sav(a.source.read_bytes());b=s.buffer(0);sb=sp.SAVEBLOCK_OFF
for i,e in enumerate((0,2,3,1)):
    u=sb+0x2c0+i*0x14c
    for off,val in [(0x10,1),(0x14,0x4000),(0x18,1),(0x1a,1),(0x34,1),(0x38,1),(0x3c,1),(0x3e,1)]:
        struct.pack_into('<H',b,u+off,val)
    b[u+0xd8:u+0xf6]=bytes(30);b[u+0xf8:u+0x120]=bytes(40)
    for j in range(3):sp.flag_put(b,48+20*e+j,0);sp.flag_put(b,128+20*e+j,0)
# Source-linked Sanctum scene ID 9, SANCTUM_FROM_XIAN entrance 32.
struct.pack_into('<hh',b,sb+452,9,32)
s.store(0,b);a.output.write_bytes(s.d)
