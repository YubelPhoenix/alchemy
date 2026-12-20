#!/usr/bin/env python3
"""Read native cartridge saves from the Round237 blade equip/remove scenario.

Read-only: never stamp a save, modify live RAM, or infer equipment state from
an inventory quantity assertion.  This fixture is level 1, class 200; it is
not a representative Wraith battle party.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from save_patch import Sav, SAVEBLOCK_OFF, flag_get


def read(path):
    raw = Path(path).read_bytes()
    b = Sav(raw).buffer(0)
    u = b[SAVEBLOCK_OFF + 0x2c0:][:0x14c]
    inv = [v for v in struct.unpack_from('<15H', u, 0xd8) if v]
    atk, df, agi = struct.unpack_from('<HHH', u, 0x3c)
    base_atk, base_df, base_agi = struct.unpack_from('<HHH', u, 0x18)
    return dict(sha256=hashlib.sha256(raw).hexdigest(), inventory=inv,
                level=u[15], class_id=u[0x129], attack=atk, defense=df,
                agility=agi, base_attack=base_atk, base_defense=base_df,
                base_agility=base_agi,
                flags={hex(n): flag_get(b, n) for n in (0xbfa, 0x8f8, 0x8f9)})


def compare(on, off):
    assert on['inventory'] == [0x219], 'blade must be equipped, exactly once'
    assert off['inventory'] == [0x19], 'blade must be retained, unequipped'
    for r in (on, off):
        assert r['flags'] == {'0xbfa': 1, '0x8f8': 1, '0x8f9': 1}
        assert (r['level'], r['class_id']) == (1, 200)
        assert (r['base_attack'], r['base_defense'], r['base_agility']) == (18, 8, 12)
    # Native Unit_Calculate applies the weapon's +128 before this class's
    # 11/10 attack multiplier. Integer truncation explains the +141 delta.
    assert on['attack'] == (18 + 128) * 11 // 10
    assert off['attack'] == 18 * 11 // 10
    assert (on['defense'], on['agility']) == (off['defense'], off['agility']) == (8, 13)
    return dict(equipped=on, removed=off,
                delta={k: on[k] - off[k] for k in ('attack', 'defense', 'agility')})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('equipped_save')
    p.add_argument('removed_save')
    a = p.parse_args()
    print(json.dumps(compare(read(a.equipped_save), read(a.removed_save)), indent=2))


if __name__ == '__main__':
    main()
