#!/usr/bin/env python3
"""Isolated post-defense cure fixture; never a naturally earned save."""
import argparse
import hashlib
import struct
from pathlib import Path

import save_patch as sp
from reward_seed import ORIGINAL
from fixture_inventory import require_party_item

PARTY = 0x1F8
UNIT_BASE = 0x2C0
UNIT_SIZE = 0x14C
INVENTORY = 0xD8
HERMES_WATER = 0xB8


def seed(raw):
    if hashlib.sha256(raw).hexdigest() != ORIGINAL:
        raise ValueError('require the recorded Pass247 diagnostic base')
    sav = sp.Sav(raw)
    buf = sav.buffer(0)
    sb = sp.SAVEBLOCK_OFF
    for member in range(8):
        sp.flag_put(buf, member, member < 4)
    buf[sb + PARTY:sb + PARTY + 8] = bytes([0, 1, 2, 3, 255, 255, 255, 255])
    garet = sb + UNIT_BASE + UNIT_SIZE + INVENTORY
    slot = garet + 8
    if struct.unpack_from('<H', buf, slot)[0] != 0:
        raise ValueError('refuse to overwrite an existing item')
    struct.pack_into('<H', buf, slot, HERMES_WATER)
    # Diagnostic-only premature-use control. Normal menu used for actual cure.
    struct.pack_into('<H', buf, sb + 0x222, 0x44B8)
    require_party_item(buf, HERMES_WATER, owner=1)
    sav.store(0, buf)
    return bytes(sav.d)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('refuse to overwrite output')
    args.out.write_bytes(seed(args.base.read_bytes()))
