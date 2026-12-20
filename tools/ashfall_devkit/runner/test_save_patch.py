"""Diagnostic stamp regression: never modify an actual input save."""
import struct
import unittest
import save_patch as sp


class DiagnosticStampTest(unittest.TestCase):
    def test_native_formula(self):
        # Known historical and integrated build resources, and minimum value.
        for digits, expected in ((b'261130052741', 0x7ade),
                                 (b'261204010108', 0x7b04),
                                 (b'000000000000', 0x1000)):
            self.assertEqual(sp.rom_build_stamp(digits + b'\n', 0x08000000), expected)

    def test_invalid_resource(self):
        for data, addr in ((b'261204010108\n', 0x07ffffff),
                           (b'26120401X108\n', 0x08000000),
                           (b'261204010108X', 0x08000000),
                           (b'2612', 0x08000000)):
            with self.assertRaises(ValueError):
                sp.rom_build_stamp(data, addr)

    def test_exact_byte_scope_and_sector_roundtrip(self):
        data = bytearray(b'\xff' * (16 * sp.SECTOR))
        for i, record in ((0, 0), (1, 3)):
            p = i * sp.SECTOR
            data[p:p + sp.HDR] = struct.pack('<7sBHH4s', b'CAMELOT', record, 0, 1, b'\0' * 4)
            data[p + sp.HDR:p + sp.SECTOR] = b'\0' * sp.PAY
        sav = sp.Sav(data)
        buf = sav.buffer(0)
        struct.pack_into('<I', buf, sp.SAVEBLOCK_OFF, 0x7ade)
        struct.pack_into('<H', buf, 0x26, 0x7ade)
        sp.flag_put(buf, 0xa74, 1)
        before = bytes(buf)
        self.assertEqual(sp.stamp_diagnostic_buffer(buf, 0x7b04), 0x7ade)
        self.assertEqual(struct.unpack_from('<I', buf, sp.SAVEBLOCK_OFF)[0], 0x7b04)
        self.assertEqual(struct.unpack_from('<H', buf, 0x26)[0], 0x7b04)
        self.assertEqual(struct.unpack_from('<I', buf, 0x2c)[0],
                         sum(struct.unpack_from('<968I', buf, sp.FLAGS_OFF)) & 0xffffffff)
        allowed = set(range(0x26, 0x28)) | set(range(0x2c, 0x30)) | set(range(0x240, 0x244))
        self.assertTrue(all(i in allowed for i, (x, y) in enumerate(zip(before, buf)) if x != y))
        sav.store(0, buf)
        self.assertEqual(sp.Sav(sav.d).buffer(0), buf)
        self.assertEqual(sp.Sav(data).buffer(0), bytes(2 * sp.PAY))

    def test_invalid_buffer(self):
        with self.assertRaises(ValueError):
            sp.stamp_diagnostic_buffer(bytearray(8), 0x7b04)
        with self.assertRaises(ValueError):
            sp.stamp_diagnostic_buffer(bytearray(2 * sp.PAY), 0x10000)


class DiagnosticBattleSeedTest(unittest.TestCase):
    def test_explicit_units_and_stale_result(self):
        buf = bytearray(2 * sp.PAY)
        for u in range(4):
            sp.flag_put(buf, u, 1)
        previous = bytes(buf)
        sp.diagnostic_battle_seed(buf, {
            'sequence_result': 1,
            'injure': {'units': [0, 1, 2, 3], 'hp': 1, 'pp': 0,
                       'gauge_hp': 0, 'gauge_pp': 0}})
        self.assertEqual(struct.unpack_from('<h', buf, sp.SAVEBLOCK_OFF + 0x236), (1,))
        for u in range(8):
            off = sp.SAVEBLOCK_OFF + 0x2c0 + u * 0x14c
            self.assertEqual(struct.unpack_from('<hh', buf, off + 0x38),
                             (1 if u < 4 else 0, 0))
        self.assertEqual(buf[:sp.SAVEBLOCK_OFF], previous[:sp.SAVEBLOCK_OFF])

    def test_legacy_injury_is_leader_only(self):
        buf = bytearray(2 * sp.PAY)
        sp.diagnostic_battle_seed(buf, {'injure': {'hp': 0, 'pp': 16}})
        off = sp.SAVEBLOCK_OFF + 0x2c0
        self.assertEqual(struct.unpack_from('<hh', buf, off + 0x38), (0, 16))
        self.assertEqual(struct.unpack_from('<hh', buf, off + 0x14), (0x1800, 0x1000))
        self.assertEqual(buf[off + 0x14c:], bytes(len(buf) - off - 0x14c))

    def test_invalid_seed_does_not_mutate(self):
        for start in ({'sequence_result': True}, {'sequence_result': 7},
                      {'sequence_result': 1, 'injure': {'units': [8], 'hp': 1, 'pp': 0}},
                      {'injure': {'units': [1], 'hp': 1, 'pp': 0}},
                      {'injure': {'units': [0, 0], 'hp': 1, 'pp': 0}},
                      {'injure': {'hp': -1, 'pp': 0}}):
            buf = bytearray(2 * sp.PAY)
            with self.assertRaises(ValueError):
                sp.diagnostic_battle_seed(buf, start)
            self.assertEqual(buf, bytes(len(buf)))


if __name__ == '__main__':
    unittest.main()
