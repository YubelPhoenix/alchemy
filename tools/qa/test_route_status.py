"""route_status reads a save without writing it and reports each step's state."""
import struct, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import route_status as rs  # also puts the save_patch runner on sys.path
from save_patch import SECTOR, HDR, SUM_BYTES, Sav, flag_put, sb_put


def image(flags_on=(), scene=0):
    """A 64 KB flash image holding save file 0 (records 0 and 3)."""
    d = bytearray(b'\xff' * 16 * SECTOR)
    for sector, rec in ((0, 0), (1, 3)):
        p = sector * SECTOR
        d[p:p + HDR] = b'CAMELOT' + bytes([rec]) + b'\0' * 8
        d[p + HDR:p + SECTOR] = b'\0' * (SECTOR - HDR)
    sav = Sav(d); buf = sav.buffer(0)
    for f in flags_on: flag_put(buf, f, 1)
    sb_put(buf, 'sceneId', scene)
    for sector in (0, 1):  # write payloads, then valid checksums
        p = sector * SECTOR
        d[p + HDR:p + HDR + 0xff0] = buf[sector * 0xff0:(sector + 1) * 0xff0]
        struct.pack_into('<H', d, p + 8, sum(d[p + HDR:p + HDR + SUM_BYTES]) & 0xffff)
    return bytes(d)


class RouteStatus(unittest.TestCase):
    def setUp(self):
        self.flags, self.scenes = rs.flag_values(), rs.scene_names()

    def states(self, data):
        r = rs.report(Sav(data).buffer(0), self.flags, self.scenes)
        return r, {s['step']: s['state'] for s in r['steps']}

    def test_every_step_flag_exists(self):
        for _, done, pending, _ in rs.STEPS:
            for name in (done, pending):
                if name: self.assertIn(name, self.flags)

    def test_fresh_save(self):
        r, st = self.states(image())
        self.assertEqual(st['Goma Cave bridge guard'], 'not reached')
        self.assertEqual(st['Lamakan trail guard'], 'not armed')
        self.assertEqual(r['scene'], self.scenes[0])
        self.assertEqual(r['retiredFlagsSet'], [])

    def test_pending_then_done(self):
        f = self.flags
        _, st = self.states(image([f['FLAG_WEYARD_ALTIN_REMNANTS_PENDING']]))
        self.assertEqual(st['Altin Remnants'], 'pending')
        _, st = self.states(image([f['FLAG_WEYARD_ALTIN_REMNANTS_PENDING'], f['FLAG_WEYARD_ALTIN_REMNANTS_CLEARED']]))
        self.assertEqual(st['Altin Remnants'], 'done')

    def test_scene_and_retired_flag(self):
        sid = self.scenes.index('AltinPeakHydrosStatue')
        r, _ = self.states(image([0x885], scene=sid))
        self.assertEqual(r['scene'], 'AltinPeakHydrosStatue')
        self.assertEqual(r['retiredFlagsSet'], ['0x885'])

    def test_never_writes(self):
        data = image([self.flags['FLAG_TRET_DEFEATED']])
        p = HERE / '_route_status_probe.sav'
        try:
            p.write_bytes(data)
            self.assertEqual(rs.main([str(p), '--file', '0', '--json']), 0)
            self.assertEqual(p.read_bytes(), data)
        finally:
            p.unlink(missing_ok=True)


if __name__ == '__main__':
    unittest.main()
