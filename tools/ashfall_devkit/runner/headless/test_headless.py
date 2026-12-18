#!/usr/bin/env python3
"""Headless backend tests on a hand-assembled ROM (no game ROM needed).
python3 tools/ashfall_devkit/runner/headless/test_headless.py   (skips if out/mgba_host is not built)"""
import shutil, struct, subprocess, sys, tempfile, time, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import headless_driver as hd  # noqa: E402


def test_rom():
    """ARM loop: count VBlank-free iterations of 'wait for VCOUNT 160' into EWRAM (one per frame) and
    copy KEYINPUT into EWRAM+4. Header checksum valid; no BIOS logo needed by mGBA's HLE BIOS."""
    w = lambda *xs: b''.join(struct.pack('<I', x) for x in xs)
    code = w(
        0xE3A00301,  # mov r0, #0x04000000         IO
        0xE3A02402,  # mov r2, #0x02000000         EWRAM
        0xE3A03000,  # mov r3, #0                  frame counter
        # frame: wait until VCOUNT == 160, then until it leaves 160
        0xE1D010B6,  # ldrh r1, [r0, #6]           VCOUNT
        0xE35100A0,  # cmp r1, #160
        0x1AFFFFFC,  # bne -> ldrh (back 2)
        0xE1D010B6,  # ldrh r1, [r0, #6]
        0xE35100A0,  # cmp r1, #160
        0x0AFFFFFC,  # beq -> ldrh (back 2)
        0xE2833001,  # add r3, r3, #1
        0xE5823000,  # str r3, [r2]
        0xE59F1008,  # ldr r1, [pc, #8]            -> KEYINPUT address
        0xE1D110B0,  # ldrh r1, [r1]
        0xE5821004,  # str r1, [r2, #4]
        0xEAFFFFF3,  # b -> first ldrh (index 3)
        0x04000130,  # KEYINPUT
    )
    rom = bytearray(0x200)
    rom[0:4] = struct.pack('<I', 0xEA00002E)            # b 0xC0
    rom[0xA0:0xAC] = b'HEADLESSTEST'; rom[0xAC:0xB0] = b'AHTE'; rom[0xB2] = 0x96
    rom[0xBD] = (-sum(rom[0xA0:0xBD]) - 0x19) & 0xff
    rom[0xC0:0xC0 + len(code)] = code
    return bytes(rom) + bytes(0x1000)


@unittest.skipUnless((HERE / 'out' / 'mgba_host').is_file(), 'out/mgba_host not built (make -C headless)')
class Headless(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp()); (self.tmp / 'rom.gba').write_bytes(test_rom())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def session(self, name='w'):
        return hd.HeadlessSession(self.tmp / 'rom.gba', self.tmp / name).start()

    def counter(self, s):
        return struct.unpack('<I', s.gdb().read(0x02000000, 4))[0]

    def test_game_time_is_exact(self):
        with self.session() as s:
            s.advance(1.0); a = self.counter(s); s.run(30); b = self.counter(s)
            self.assertEqual(s.frames, 90); self.assertEqual(b - a, 30)

    def test_keys_reach_the_key_register_and_release(self):
        with self.session() as s:
            s.advance(0.2); s._cmd(f'keys {hd.KEYMASK["A"] | hd.KEYMASK["UP"]}'); s.run(2)
            held = struct.unpack('<H', s.gdb().read(0x02000004, 2))[0]
            self.assertEqual(held & 0x41, 0)                # active-low: A and UP pressed
            s._cmd('keys 0'); s.run(2)
            self.assertEqual(struct.unpack('<H', s.gdb().read(0x02000004, 2))[0] & 0x3ff, 0x3ff)

    def test_state_round_trip(self):
        with self.session() as s:
            s.advance(1.0); s.save_state(1); a = self.counter(s); s.advance(2.0)
            self.assertGreater(self.counter(s), a); s.load_state(1); self.assertEqual(self.counter(s), a)

    def test_writes_refused_unless_allowed(self):
        with self.session() as s:
            with self.assertRaises(PermissionError):
                s.gdb().write(0x02000100, b'\x01')
            s.gdb().write(0x02000100, b'\xab', allow=True); self.assertEqual(s.gdb().read(0x02000100, 1), b'\xab')

    def test_frame_capture(self):
        with self.session() as s:
            s.advance(0.1); im = s.frame(self.tmp / 'f.png'); self.assertEqual(im.size, (240, 160))

    def test_parallel_sessions_are_independent(self):
        def job(i):
            with self.session(f'p{i}') as s:
                s.run(60 * (i + 1)); return self.counter(s)
        with ThreadPoolExecutor(4) as ex:
            got = list(ex.map(job, range(4)))
        self.assertEqual(got, [60 * (i + 1) - 1 for i in range(4)])   # the first frame starts mid-count

    def test_speed(self):
        with self.session() as s:
            t = time.monotonic(); s.run(6000); dt = time.monotonic() - t
        print(f'\n  headless speed on the test ROM: {6000 / dt:.0f} frames/s')
        self.assertLess(dt, 30)


if __name__ == '__main__':
    unittest.main(verbosity=1)


class _FakeHost:
    """Stands in for mgba_host: counts frames and records the key register, nothing else."""
    def __init__(self):
        self.frame = 0; self.keys = []


def _fake_session():
    s = hd.HeadlessSession.__new__(hd.HeadlessSession)
    s.frames = 0; s.timeline = []; s._mask = 0; host = _FakeHost(); s.host_fake = host

    def cmd(line):
        op, *arg = line.split()
        if op == 'run':
            host.frame += int(arg[0]); return str(host.frame)
        if op == 'keys':
            host.keys.append((host.frame, int(arg[0]))); return ''
        raise AssertionError(line)
    s._cmd = cmd
    return s


def test_recorded_timeline_replays_the_same_key_register():
    live = _fake_session()
    live.run(10); live.hold(['A'], 7); live.run(30); live.hold(['UP', 'B'], 3); live.run(5)
    rec = list(live.timeline)
    assert rec == [[10, 1], [17, 0], [47, 66], [50, 0]]
    again = _fake_session()
    pos = again.replay_until(rec, 20)
    assert again.frames == 20 and pos == 2
    again.replay_until(rec, live.frames, pos)
    assert again.host_fake.keys == live.host_fake.keys and again.frames == live.frames


def test_replay_refuses_a_route_behind_the_session():
    import pytest
    s = _fake_session(); s.run(100)
    with pytest.raises(hd.HeadlessError):
        s.replay_until([[50, 1]], 120)


def test_native_pixel_replay_on_synthetic_cartridge(tmp_path):
    """Real mGBA, synthetic ROM: same controller timeline and decoded pixels."""
    import pytest
    try: hd.host_path()
    except FileNotFoundError: pytest.skip('headless host not built')
    sys.path.insert(0,str(HERE.parent))
    from ashfall_runner import visual_fingerprint
    rom=tmp_path/'fixture.gba'; rom.write_bytes(test_rom())
    with hd.HeadlessSession(rom,tmp_path/'live').start() as live:
        live.run(30); live.press('RIGHT',0.1); live.press('A',0.1); live.run(20)
        live.frame(tmp_path/'live.png'); frames=live.frames; timeline=live.timeline[:]
        ram=live.gdb().read(0x02000000,6)
    with hd.HeadlessSession(rom,tmp_path/'replay').start() as replay:
        assert replay.replay_until(timeline,frames)==len(timeline)
        replay.frame(tmp_path/'replay.png')
        assert replay.gdb().read(0x02000000,6)==ram
    assert visual_fingerprint(tmp_path/'live.png')==visual_fingerprint(tmp_path/'replay.png')
