import struct, unittest, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import vram_check as v
F = 0xff
def world(ents):                       # ents: {id:(offset,size)}
    e = [(0, 0xffff)] * 96; o = [F] * 512
    for i, (off, sz) in ents.items():
        e[i] = (sz, off)
        for b in range(off // 64, (off + sz) // 64): o[b] = i
    return e, o
def oam(*sprites):                     # (tile,w=64,h=64) 8bpp square 64x64
    raw = bytearray(b'\x00\x02' * 0 + bytes(1024))
    for i in range(128): struct.pack_into('<HHH', raw, 8 * i, 0x0200, 0, 0)     # disabled
    for i, t in enumerate(sprites): struct.pack_into('<HHH', raw, 8 * i, 0x2000, 0xC000, t)   # 8bpp square, size 3 = 64x64
    return bytes(raw)
class T(unittest.TestCase):
    def test_clean(self):
        e, o = world({0: (0, 4096), 1: (4096, 4096)}); r = v.analyse(e, o, oam(0, 128)); self.assertEqual(r['errors'], 0); self.assertEqual(r['free_bytes'], 32768 - 8192)
    def test_mia_signature_failed_alloc_tile_zero(self):        # Pass 274: owner-less entry, renderer still draws tile 0
        e, o = world({1: (0, 4096), 2: (4096, 4096)}); e[3] = (4096, 0xffff)
        r = v.analyse(e, o, oam(0, 128, 0)); rules = {x['rule'] for x in r['findings'] if x['sev'] == 'error'}; self.assertTrue({'V1'} <= rules, rules)
        e2, o2 = world({2: (4096, 4096)}); e2[3] = (4096, 0xffff); r2 = v.analyse(e2, o2, oam(0)); self.assertIn('V6', {x['rule'] for x in r2['findings'] if x['sev'] == 'error'})
    def test_ownership_and_overlap(self):
        e, o = world({0: (0, 4096)}); o[10] = 5; self.assertTrue({'V2', 'V3'} <= {x['rule'] for x in v.analyse(e, o)['findings']})
        e, o = world({0: (0, 4096), 1: (2048, 4096)}); self.assertIn('V4', {x['rule'] for x in v.analyse(e, o)['findings']})
    def test_out_of_bounds(self):
        e, o = world({}); e[0] = (4096, 30720); self.assertIn('V5', {x['rule'] for x in v.analyse(e, o)['findings']})
    def test_ui_sprite_is_warning_only(self):
        e, o = world({0: (0, 4096)}); r = v.analyse(e, o, oam(200)); self.assertEqual(r['errors'], 0); self.assertTrue(any(x['rule'] == 'V6' and x['sev'] == 'warning' for x in r['findings']))
    def test_summary_peak(self):
        e, o = world({0: (0, 4096)}); s = [v.analyse(e, o)]; e, o = world({0: (0, 4096), 1: (4096, 16384)}); s.append(v.analyse(e, o)); m = v.summarize(s); self.assertEqual(m['peak_used_bytes'], 20480); self.assertEqual(m['min_free_bytes'], 32768 - 20480)
if __name__ == '__main__': unittest.main()
