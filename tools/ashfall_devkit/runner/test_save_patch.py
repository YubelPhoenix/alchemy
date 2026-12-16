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


if __name__ == '__main__':
    unittest.main()
