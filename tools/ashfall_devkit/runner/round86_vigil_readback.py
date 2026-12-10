#!/usr/bin/env python3
"""Read native post-equip/unequip saves; no save edits or combat simulation."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
import save_patch as sp


def read(path):
    raw = Path(path).read_bytes()
    b = sp.Sav(raw).buffer(0)
    u = b[sp.SAVEBLOCK_OFF + 0x2c0:][:0x14c]
    items = [v for v in struct.unpack_from('<15H', u, 0xd8) if v & 0x1ff == 0x0e]
    assert len(items) == 1
    return dict(sha256=hashlib.sha256(raw).hexdigest(), equipped=bool(items[0] & 0x200),
                level=u[0xf], class_id=u[0x129], hp_regen=u[0x44],
                venus_power=struct.unpack_from('<h', u, 0x48)[0],
                venus_resist=struct.unpack_from('<h', u, 0x4a)[0],
                hp_max=struct.unpack_from('<h', u, 0x34)[0],
                defense=struct.unpack_from('<H', u, 0x3e)[0])


def compare(on, off):
    a, b = read(on), read(off)
    assert a['equipped'] and not b['equipped']
    assert a['level'] == b['level'] and a['class_id'] == b['class_id']
    delta = {k:a[k]-b[k] for k in ('hp_regen','venus_power','venus_resist','hp_max','defense')}
    assert delta == dict(hp_regen=6, venus_power=0, venus_resist=15, hp_max=0, defense=0), delta
    return dict(equipped=a, removed=b, delta=delta)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('equipped'); p.add_argument('removed')
    a = p.parse_args()
    print(json.dumps(compare(a.equipped, a.removed), indent=2))
