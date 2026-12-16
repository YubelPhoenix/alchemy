"""Read-only inventory preflight for synthetic diagnostic save buffers.

Offsets are pinned by SaveBlock and Unit static assertions. Party order is
read using the count of FLAG_IN_PARTY bits, as in Party_ListMembers.
This does not validate natural item acquisition or combat readiness.
"""
import struct
import save_patch as sp

PARTY_OFFSET = 0x1F8
UNIT_OFFSET = 0x2C0
UNIT_SIZE = 0x14C
INVENTORY_OFFSET = 0xD8
CHARACTER_COUNT = 8
SLOT_COUNT = 15
ITEM_ID_MASK = 0x1FF


def party_members(buf):
    if len(buf) != 2 * sp.PAY:
        raise ValueError('invalid diagnostic save buffer size')
    flagged = {i for i in range(CHARACTER_COUNT) if sp.flag_get(buf, i)}
    start = sp.SAVEBLOCK_OFF + PARTY_OFFSET
    ordered = tuple(buf[start:start + len(flagged)])
    if not flagged or len(set(ordered)) != len(ordered) or set(ordered) != flagged:
        raise ValueError('diagnostic party flags and native order disagree')
    return ordered


def require_party_item(buf, item_id, *, owner=None):
    """Return (member, slot) matches; fail if an expected item is inaccessible."""
    if type(item_id) is not int or not 1 <= item_id <= ITEM_ID_MASK:
        raise ValueError('invalid item id')
    members = party_members(buf)
    if owner is not None and owner not in members:
        raise ValueError(f'expected item owner {owner} is not in the diagnostic party')
    matches = []
    for member in members:
        if owner is not None and member != owner:
            continue
        start = sp.bidx(sp.SAVEBLOCK_OFF + UNIT_OFFSET + UNIT_SIZE * member + INVENTORY_OFFSET)
        slots = struct.unpack_from(f'<{SLOT_COUNT}H', buf, start)
        for index, value in enumerate(slots):
            if value == 0:
                break  # native inventory menus stop at the first empty slot
            if value & ITEM_ID_MASK == item_id:
                matches.append((member, index))
    if not matches:
        raise ValueError(f'item {item_id:#x} is absent from accessible diagnostic inventory')
    return tuple(matches)
