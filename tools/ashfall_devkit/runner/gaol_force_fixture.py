#!/usr/bin/env python3
"""Prepare a separate diagnostic save with an equipped Orb of Force.

The native shortcut validator clears unlearned Force after menu/dialogue
processing. A shortcut ID alone is not a valid test fixture. This utility
never edits the supplied save and never changes production progression.
The ordinary runner subsequently assigns shortcuts and stamps the fixture.
"""
import argparse
import struct
from pathlib import Path
import save_patch as sp

ORB = 0xc8
FORCE = 0x8e
EQUIPPED = 0x200
FROM_ITEM = 0x4000
UNIT = sp.SAVEBLOCK_OFF + 0x2c0  # Isaac, Unit layout verified in battle_unit.h
PSYNERGY = UNIT + 0x58
INVENTORY = UNIT + 0xd8


def prepare(data):
    sav = sp.Sav(data)
    buf = sav.buffer(0)
    if not sp.flag_get(buf, 0) or bytes(buf[UNIT:UNIT+5]) != b'Isaac':
        raise ValueError('Expected diagnostic save with Isaac in party')
    slots = list(struct.unpack_from('<15H', buf, INVENTORY))
    abilities = [struct.unpack_from('<H', buf, PSYNERGY + i*4)[0] for i in range(32)]
    if not any((a & 0x3fff) == 0x8c for a in abilities):
        raise ValueError('Fixture lacks Move')
    if any((v & 0x1ff) == ORB for v in slots) or any((a & 0x3fff) == FORCE for a in abilities):
        raise ValueError('Use an unmodified early-game fixture without Force')
    if 0 not in slots or 0 not in abilities:
        raise ValueError('No empty equipment or Psynergy slot')
    inv = INVENTORY + slots.index(0)*2
    action = PSYNERGY + abilities.index(0)*4
    if any(buf[action:action+4]):
        raise ValueError('Empty action slot has unexpected payload')
    struct.pack_into('<H', buf, inv, ORB | EQUIPPED)
    struct.pack_into('<H', buf, action, FORCE | FROM_ITEM)
    sav.store(0, buf)
    return bytes(sav.d)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('destination', type=Path)
    a = p.parse_args()
    if a.source.resolve() == a.destination.resolve():
        p.error('Refusing to overwrite original save')
    a.destination.write_bytes(prepare(a.source.read_bytes()))
    print('DIAGNOSTIC fixture: equipped Orb of Force and item-granted Force; no natural progression claim')


if __name__ == '__main__':
    main()
