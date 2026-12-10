#!/usr/bin/env python3
"""Read cartridge files from the native Hard Nut reward/use chain.

Read-only: verifies actual saved base defense and the persistent one-time reward,
not the synthetic party's representative balance or natural quest acquisition.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import save_patch as sp

ITEM = 0xc2
CLAIM = 0xb3f
PREREQUISITE = 0xb3e


def read(path):
    raw = Path(path).read_bytes()
    b = sp.Sav(raw).buffer(0)
    units = []
    count = 0
    for unit in range(8):
        off = sp.SAVEBLOCK_OFF + 0x2c0 + unit * 0x14c
        stats = struct.unpack_from('<HHH', b, off + 0x18)
        units.append(dict(level=b[off + 15], base_attack=stats[0],
                          base_defense=stats[1], base_agility=stats[2],
                          base_hp=struct.unpack_from('<H', b, off+0x10)[0],
                          base_pp=struct.unpack_from('<H', b, off+0x12)[0],
                          base_luck=b[off+0x1e],
                          defense=struct.unpack_from('<H', b, off+0x3e)[0],
                          class_id=b[off+0x129]))
        count += sum((v >> 11) + 1 for v in struct.unpack_from('<15H', b, off+0xd8) if v & 0x1ff == ITEM)
    return dict(sha256=hashlib.sha256(raw).hexdigest(),
                claimed=sp.flag_get(b, CLAIM), prerequisite=sp.flag_get(b, PREREQUISITE),
                hard_nut_count=count, units=units)


def compare(before, consumed, after_repeat):
    a, b, c = map(read, (before, consumed, after_repeat))
    assert all(x['claimed'] == x['prerequisite'] == 1 for x in (a,b,c))
    assert [x['hard_nut_count'] for x in (a,b,c)] == [1,0,0]
    for i, (x,y,z) in enumerate(zip(a['units'], b['units'], c['units'])):
        for k in ('level','base_attack','base_agility','base_hp','base_pp','base_luck'):
            assert x[k] == y[k] == z[k], (i,k,x[k],y[k],z[k])
        assert y['base_defense'] == z['base_defense']
        if i:
            assert x['base_defense'] == y['base_defense']
    delta = b['units'][0]['base_defense'] - a['units'][0]['base_defense']
    assert 2 <= delta <= 4, delta  # native power 3 plus -1/0/+1
    assert a['units'][0]['class_id'] == b['units'][0]['class_id'] == c['units'][0]['class_id']
    assert b['units'][0]['defense'] > a['units'][0]['defense']
    assert b['units'][0]['defense'] == c['units'][0]['defense']
    return dict(before=a, consumed=b, after_repeat=c, base_defense_delta=delta,
                displayed_defense_delta=b['units'][0]['defense']-a['units'][0]['defense'])


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('before');p.add_argument('consumed');p.add_argument('after_repeat');a=p.parse_args()
    print(json.dumps(compare(a.before,a.consumed,a.after_repeat),indent=2))
