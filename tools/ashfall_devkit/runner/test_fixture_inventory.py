"""Prevent a recurrence of R540's inactive Garet fixture error."""
import struct
import unittest
import save_patch as sp
from fixture_inventory import party_members, require_party_item


class FixtureInventoryTest(unittest.TestCase):
    def setUp(self):
        self.buf = bytearray(2 * sp.PAY)
        self.roster(0, 1)

    def roster(self, *members):
        for i in range(8):
            sp.flag_put(self.buf, i, i in members)
        start = sp.SAVEBLOCK_OFF + 0x1F8
        self.buf[start:start + 8] = bytes(members) + bytes([255] * (8 - len(members)))

    def item(self, member, slot, value):
        start = sp.bidx(sp.SAVEBLOCK_OFF + 0x2C0 + 0x14C * member + 0xD8)
        struct.pack_into('<H', self.buf, start + 2 * slot, value)

    def test_inactive_owner_is_rejected(self):
        self.item(1, 0, 0xB8)
        self.roster(0)
        with self.assertRaisesRegex(ValueError, 'not in the diagnostic party'):
            require_party_item(self.buf, 0xB8, owner=1)
        with self.assertRaisesRegex(ValueError, 'absent'):
            require_party_item(self.buf, 0xB8)

    def test_accessible_stacked_item_and_read_only(self):
        self.item(1, 0, 0x40B8)
        before = bytes(self.buf)
        self.assertEqual(require_party_item(self.buf, 0xB8, owner=1), ((1, 0),))
        self.assertEqual(bytes(self.buf), before)

    def test_unreachable_slot_after_gap_is_rejected(self):
        self.item(1, 1, 0xB8)
        with self.assertRaisesRegex(ValueError, 'absent'):
            require_party_item(self.buf, 0xB8)

    def test_flag_order_mismatch_is_rejected(self):
        self.buf[sp.SAVEBLOCK_OFF + 0x1F9] = 0
        with self.assertRaisesRegex(ValueError, 'disagree'):
            party_members(self.buf)

    def test_highest_member_order(self):
        self.roster(7, 0)
        self.item(7, 0, 0xB8)
        self.assertEqual(party_members(self.buf), (7, 0))
        self.assertEqual(require_party_item(self.buf, 0xB8), ((7, 0),))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            party_members(bytearray(10))
        for item in (0, 512, True):
            with self.assertRaises(ValueError):
                require_party_item(self.buf, item)
