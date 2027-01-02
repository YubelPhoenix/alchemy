"""Plays the built game for the checks in this folder: puts the party anywhere with any story flags, and reads what is on the screen.
Needs three things which are never in the repository: ASHFALL_ROM (a built game), ASHFALL_SAVE (any mGBA save) and ASHFALL_MGBA_HOST (runner/headless).
    g = Game('Lalivero', 20, (244, 430), on=['FLAG_COLOSSO_OVER'], off=[]); g.press('A'); g.people(); g.box(); g.stop()"""
import os, re, struct, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; SRC = ROOT/'games/tbs/src'; KIT = ROOT/'tools/ashfall_devkit/runner'
sys.path[:0] = [str(KIT), str(KIT/'headless')]
import save_patch as sp
from headless_driver import HeadlessSession
ROM = os.environ.get('ASHFALL_ROM', ''); SAVE = os.environ.get('ASHFALL_SAVE', '')
ready = lambda: all(p and Path(p).is_file() for p in (ROM, SAVE, os.environ.get('ASHFALL_MGBA_HOST', str(KIT/'headless/out/mgba_host'))))
SCENES = re.findall(r'^\s*scene (\w*),', (SRC/'field/scenes.s').read_text().split('gScenes:')[1], re.M)
FLAGS = {k: int(v, 16) for k, v in re.findall(r'#define\s+(FLAG_\w+)\s+(0x[0-9a-fA-F]+)', (ROOT/'games/tbs/include/flags.h').read_text())}
flag = lambda n: n if isinstance(n, int) else FLAGS[n]
SAVEBLOCK, FLAGBITS, CELLS, FIELD, SNAPSHOT = 0x02000240, 0x02000040, 0x02010000, 0x03001ebc, 0x1104
BUSY = 0x104                                       # set from Event_Start to Event_End
class Person:
    """an actor on the map: id, place in pixels, facing in 1/65536 turns (0 east, 0x4000 south, 0x8000 west, 0xc000 north)"""
    def __init__(s, i, raw):
        s.id = i; s.facing, = struct.unpack_from('<H', raw, 6); s.x, s.y, s.z = (v/65536 for v in struct.unpack_from('<3i', raw, 8)); s.scale = struct.unpack_from('<i', raw, 0x18)[0]/65536
        s.layer = raw[0x22]; s.sprite_kind = raw[0x54] & 15; s.transparent = False; s.sprite, = struct.unpack_from('<I', raw, 0x50); s.seen = bool(raw[0x54] & 15) and 0x02000000 <= s.sprite < 0x04000000; s.solid = raw[0x59] & 1; s.look = None
    cell = property(lambda s: (int(s.x)//16, int(s.z)//16))
def fully_transparent_sprite(read, sprite):
    """Only classify a single Sprite as hidden when every declared anim is transparent.

    Sprite.count + entries and SpriteAnim.colorMode are defined by field/animspr.h.
    Unknown or incomplete sprite metadata is not evidence of invisibility.
    """
    raw = read(sprite+0x27, 17)
    count = raw[0]
    if not 1 <= count <= 4:
        return False
    entries = struct.unpack_from('<4I', raw, 1)[:count]
    return all(0x02000000 <= e < 0x04000000 and read(e+5, 1)[0] == 15 for e in entries)

class Game(HeadlessSession):
    def __init__(s, scene, entrance, at, on=(), off=(), party=(0, 1, 2, 3), rom=None, edit=None, fresh=False, sarah_return_flags=()):
        rom = rom or ROM; data = Path(rom).read_bytes(); stamp = re.search(rb'(?<!\d)2[4-9][01]\d[0-3]\d{7}\n', data).start()+0x08000000
        save = sp.Sav(Path(SAVE).read_bytes()); b = save.buffer(0)
        for k, v in (('sceneId', SCENES.index(scene)), ('entrance', entrance), ('x', at[0] << 16), ('y', 0), ('z', at[1] << 16), ('layer', 0)): sp.sb_put(b, k, v)
        for n in on: sp.flag_put(b, flag(n), 1)
        for n in (0x20, 0x21, *off): sp.flag_put(b, flag(n), 0)
        i = sp.bidx(SNAPSHOT); b[i:i+32] = b'\xff'*32
        for n in range(8): sp.flag_put(b, n, n in party)
        o = sp.SAVEBLOCK_OFF; b[o+504:o+512] = bytes([*party, 0, 0, 0, 0, 0, 0, 0, 0])[:8]
        b[o+0x1f4:o+0x1f8] = struct.pack('<I', party[0])                        # whoever comes first leads, and is the one drawn on the map
        if edit: edit(b)
        sp.stamp_diagnostic_buffer(b, sp.rom_build_stamp(data, stamp)); save.store(0, b); s.tmp = tempfile.TemporaryDirectory(); p = Path(s.tmp.name)/'start.sav'; p.write_bytes(save.d)
        super().__init__(rom, Path(s.tmp.name)/'run', p); s.start(); s.advance(6)
        for k in ('START', 'START'): s.press(k, 1.5)
        if fresh: s.walk_in(scene, sarah_return_flags); return
        for _ in range(8):
            s.press('A', 1.2)
            if s.scene() not in ('Title', 'FileScreen'): break
        s.advance(3)
    def walk_in(s, scene, sarah_return_flags=()):
        """A loaded game keeps the party where it was saved (FLAG_KEEP_PARTY_POSITION), and the scenes Weyard came with do not start then. So the flag is taken off again, frame by frame,
        while the place is being loaded: the party comes in by the entrance, as it does in play. (1 January 2027: this is why only Nereth's scenes were ever watched.)"""
        n = flag('FLAG_KEEP_PARTY_POSITION'); a = FLAGBITS+(n >> 3); done = 0
        allowed = {'FLAG_DARK_SARAH_PENDING', 'FLAG_DARK_SARAH_STAGE_BIT0', 'FLAG_DARK_SARAH_STAGE_BIT1'}
        if any(f not in allowed for f in sarah_return_flags):
            raise ValueError('only Sarah return flags can be restored after loading')
        restored = False
        for k in range(1500):
            if k % 72 < 4 and s.scene() in ('Title', 'FileScreen'): s.hold(['A'], 1)
            else: s.run(1)
            v = s.rd(a, 1)[0]
            if v >> (n & 7) & 1:
                # FileScreen intentionally clears stale pending battle flags on
                # resume. Only a synthetic Sarah battle-return test restores
                # its declared pending bits here, after that cleanup and before
                # field initialization. Never alter ordinary save loading.
                if sarah_return_flags and not restored and s.scene() == scene:
                    for f in sarah_return_flags:
                        bit = flag(f); addr = FLAGBITS+(bit >> 3)
                        byte = s.rd(addr, 1)[0]
                        s._cmd(f'write {addr:#x} {byte | (1 << (bit & 7)):02x}')
                    restored = True
                s._cmd(f'write {a:#x} {v & ~(1 << (n & 7)):02x}'); done = k
            if done and k > done+50 and s.scene() not in ('Title', 'FileScreen') and s.field() and s.person(0): break
        if sarah_return_flags and not restored:
            raise RuntimeError('Sarah diagnostic never reached checked post-load setup')
    def stop(s): super().stop(); s.tmp.cleanup()
    def rd(s, a, n): return bytes.fromhex(s._cmd(f'read {a:#x} {n}'))
    def word(s, a): return struct.unpack('<I', s.rd(a, 4))[0]
    def scene(s): i, = struct.unpack('<H', s.rd(SAVEBLOCK+0x1c0, 2)); return SCENES[i] if i < len(SCENES) else f'sequence {i}'
    def flag(s, n): n = flag(n); return s.rd(FLAGBITS+(n >> 3), 1)[0] >> (n & 7) & 1
    def busy(s): return s.flag(BUSY)
    def field(s): f = s.word(FIELD); return f if 0x02000000 <= f < 0x02040000 else 0
    def person(s, i):
        f = s.field(); p = s.word(f+0x14+4*i) if f else 0; return Person(i, s.rd(p, 0x5c)) if 0x02000000 <= p < 0x04000000 else None
    def people(s):
        f = s.field()
        if not f: return []
        out = [Person(i, s.rd(p, 0x5c)) for i, p in enumerate(struct.unpack('<66I', s.rd(f+0x14, 264))) if 0x02000000 <= p < 0x04000000]
        for q in out:
            if q.seen and q.sprite_kind == 1:
                q.transparent = fully_transparent_sprite(s.rd, q.sprite)
            if q.seen and 0x02000000 <= (e := s.word(q.sprite+0x28)) < 0x04000000: q.look, = struct.unpack('<h', s.rd(e, 2))
        return out
    def _window(s, at):
        f = s.field(); w = s.word(f+at) if f else 0
        if not 0x02000000 <= w < 0x04000000: return None
        a = struct.unpack('<8H', s.rd(w+8, 16)); return (a[2]*8, a[3]*8, (a[2]+a[0])*8, (a[3]+a[1])*8) if a[4] and a[7] else None
    def box(s): return s._window(0x1f8)                 # the open message, in pixels of the screen
    def portrait(s): return s._window(0x1fc)
    def speaker(s): f = s.field(); return s.word(f+0x1f4) & 0xfff if f else -1
    def camera(s):
        f = s.field(); c = s.word(f+0x1e0) if f else 0
        if not c: return None
        x, y, z = struct.unpack('<3i', s.rd(c+8, 12)); return x/65536, z/65536
    def cell(s, x, z): return s.rd(CELLS+(z*128+x)*4, 4)
    def windows(s):
        """how many windows are up at all: a face or a box left behind shows here"""
        w = s.word(0x03001e50+15*4)
        if not 0x02000000 <= w < 0x04000000: return 0
        up = [struct.unpack('<8H', s.rd(w+1280+0x24*i+8, 16)) for i in range(8)]                    # width, height, x, y, opened, animation, state, flags
        return sum(a[7] != 0 and not (a[1] == 3 and a[2] == 0 and a[3] == 17) for a in up)          # the last is the Select talk waiting (party_talk.c), which belongs there
