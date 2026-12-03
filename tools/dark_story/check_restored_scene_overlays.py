#!/usr/bin/env python3
"""Pass 14 English ROM guard: detect stale Pass 12 Imil/Mercury overlays.
Update this baseline deliberately when either scene or its linked code changes.
This is a binary regression check, not a gameplay test.
"""
import hashlib, struct, sys
from pathlib import Path
DIRECTORY=0x344000
BASE=0x08000000
EXPECTED={0x399:'855da875b856ab6a9b9dbe3e9b8c9d401c05dbe856f4bd58d0cde2d305d2f811',0x39c:'b23e2ccc7db5d47ff8da464789ea00a7143a48f84e8ae4fb9046833fb332ea72'}

def overlay(rom, resource):
    a,b=struct.unpack_from('<II',rom,DIRECTORY+4*resource)
    a-=BASE; b-=BASE
    if not 0<=a<b<=len(rom):
        raise ValueError(f'Invalid overlay extent for {resource:#x}')
    return rom[a:b]

def check(rom):
    failures=[]
    for resource, expected in EXPECTED.items():
        actual=hashlib.sha256(overlay(rom,resource)).hexdigest()
        print(f'{resource:#x}: {actual} {"OK" if actual==expected else "MISMATCH"}')
        if actual!=expected: failures.append(resource)
    return not failures

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('Usage: check_restored_scene_overlays.py path/to/english-rom.gba')
    raise SystemExit(0 if check(Path(sys.argv[1]).read_bytes()) else 1)
