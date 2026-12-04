#!/usr/bin/env python3
"""Diagnostic save-state builder (reusable for any location): patch an mGBA .sav (64 KB flash, 16 x 4 KB sectors) so a QA run can START
in a chosen scene with chosen flags.  EVERY run that uses it is 'diagnostic start', never natural progression; the CLI prints that label.

Format (from src/runtime/runtime/save.c, include/save.h): sector = 16-byte header (7B 'CAMELOT', u8 recordId, u16 checksum, u16 counter,
4B reserved) + 0xff0 payload; checksum = low 16 bits of the byte-sum of the first 0xfe8 payload bytes; save file n = records n and n+3
(newest counter wins), their payloads concatenated == gSaveBuffer, which holds gGameFlagBytes at +0x40 and gSaveBlock at +0x240 (ELF-verified).
Usage: save_patch.py IN.sav OUT.sav --file 0 --scene SceneId_Bilibin --elf tbs-en.elf [--entrance N] [--xz X Z] [--flag 0xa46 ...] [--clear 0x..]
"""
import argparse, struct, subprocess, sys
SECTOR, HDR, PAY, SUM_BYTES = 0x1000, 16, 0xff0, 0xfe8
FLAGS_OFF, SAVEBLOCK_OFF = 0x40, 0x240
SB = dict(sceneId=(448, 2), entrance=(450, 2), x=(476, 4), y=(480, 4), z=(484, 4), layer=(492, 2))   # same offsets as qt_driver.SAVE_FIELDS

class Sav:
    def __init__(self, data): self.d = bytearray(data); assert len(self.d) >= 16 * SECTOR, 'need 64 KB flash image'
    def sectors(self):
        for i in range(16):
            h = self.d[i * SECTOR:i * SECTOR + HDR]
            if h[:7] == b'CAMELOT' and h[7] != 16:
                yield i, h[7], struct.unpack_from('<H', h, 8)[0], struct.unpack_from('<H', h, 10)[0]
    def sector_of(self, rec):
        c = [(cnt, i) for i, r, ck, cnt in self.sectors() if r == rec and self._ok(i)]
        if not c: raise KeyError(f'no valid sector for record {rec}')
        return max(c)[1]
    def _sum(self, i):
        p = i * SECTOR + HDR; return sum(self.d[p:p + SUM_BYTES]) & 0xffff
    def _ok(self, i): return self._sum(i) == struct.unpack_from('<H', self.d, i * SECTOR + 8)[0]
    def buffer(self, f):
        return bytearray(self.d[self.sector_of(f) * SECTOR + HDR:][:PAY] + self.d[self.sector_of(f + 3) * SECTOR + HDR:][:PAY])
    def store(self, f, buf):
        for k, rec in enumerate((f, f + 3)):
            i = self.sector_of(rec); p = i * SECTOR + HDR
            self.d[p:p + PAY] = buf[k * PAY:(k + 1) * PAY]
            struct.pack_into('<H', self.d, i * SECTOR + 8, self._sum(i))
def flag_get(buf, n): return (buf[FLAGS_OFF + ((n & 0xfff) >> 3)] >> (n & 7)) & 1
def flag_put(buf, n, v):
    i = FLAGS_OFF + ((n & 0xfff) >> 3); b = 1 << (n & 7); buf[i] = (buf[i] | b) if v else (buf[i] & ~b & 0xff)
def sb_get(buf, k):
    o, n = SB[k]; return int.from_bytes(buf[SAVEBLOCK_OFF + o:SAVEBLOCK_OFF + o + n], 'little', signed=True)
def sb_put(buf, k, v):
    o, n = SB[k]; buf[SAVEBLOCK_OFF + o:SAVEBLOCK_OFF + o + n] = (v & ((1 << 8 * n) - 1)).to_bytes(n, 'little')
def symbol(elf, name):
    out = subprocess.run(['nm', elf], capture_output=True, text=True).stdout
    for l in out.splitlines():
        p = l.split()
        if len(p) == 3 and p[2] == name: return int(p[0], 16)
    raise KeyError(name)
def bidx(off):
    """gSaveBuffer offset -> index into the concatenated 2x0xff0 payloads: file halves are written from buffer+0 and buffer+0x1000 (the 16 bytes
    between 0xff0 and 0x1000 are never saved). Verified: gActorSnapshot slots (32 x 0xff) line up only with this mapping."""
    return off if off < PAY else off - (0x1000 - PAY)
def snapshot_move(buf, snap_off, xz, empty=0xff, cap=32):
    """Continue restores the party from gActorSnapshot (struct Actor 0x70 B at +0x20; x@+8, z@+16, 16.16), NOT from gSaveBlock x/z, so the
    snapshot must move too. snap_off = gActorSnapshot - 0x02000000 (ELF)."""
    n = 0; snap_off = bidx(snap_off)
    for i in range(cap):
        if buf[snap_off + i] == empty: continue
        a = snap_off + 0x20 + 0x70 * i
        buf[a + 8:a + 12] = ((xz[0] & 0xffff) << 16).to_bytes(4, 'little'); buf[a + 16:a + 20] = ((xz[1] & 0xffff) << 16).to_bytes(4, 'little'); n += 1
    return n
def patch(sav_bytes, f=0, scene=None, entrance=None, xz=None, set_flags=(), clear_flags=(), layer=None, snap_off=None):
    s = Sav(sav_bytes); b = s.buffer(f)
    if scene is not None: sb_put(b, 'sceneId', scene)
    if entrance is not None: sb_put(b, 'entrance', entrance)
    if xz: sb_put(b, 'x', xz[0] << 16); sb_put(b, 'z', xz[1] << 16)
    if layer is not None: sb_put(b, 'layer', layer)
    if xz and snap_off is not None: snapshot_move(b, snap_off, xz)
    for n in set_flags: flag_put(b, n, 1)
    for n in clear_flags: flag_put(b, n, 0)
    s.store(f, b); return bytes(s.d)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--file', type=int, default=0)
    ap.add_argument('--scene'); ap.add_argument('--elf'); ap.add_argument('--snapshot-sym', default='gActorSnapshot'); ap.add_argument('--entrance', type=int); ap.add_argument('--xz', type=int, nargs=2)
    ap.add_argument('--flag', type=lambda x: int(x, 0), action='append', default=[]); ap.add_argument('--clear', type=lambda x: int(x, 0), action='append', default=[])
    a = ap.parse_args(); sid = symbol(a.elf, a.scene) if a.scene else None
    snap = (symbol(a.elf, a.snapshot_sym) - 0x02000000) if (a.xz and a.elf) else None
    out = patch(open(a.src, 'rb').read(), a.file, sid, a.entrance, a.xz, a.flag, a.clear, snap_off=snap); open(a.dst, 'wb').write(out)
    print(f'DIAGNOSTIC START SAVE written: {a.dst} scene={a.scene}({sid}) flags set={[hex(x) for x in a.flag]} cleared={[hex(x) for x in a.clear]} -- not natural progression')
if __name__ == '__main__': main()


def rom_build_stamp(rom_bytes, stamp_symbol_addr):
    """Low-half save build stamp the ROM computes (units.c BuildStamp_GetTime): six ASCII digits hhmmss at the Resource_BuildStamp symbol."""
    d = rom_bytes[stamp_symbol_addr - 0x08000000:][:6].decode('ascii'); h, m, sec = int(d[0:2]), int(d[2:4]), int(d[4:6])
    return ((((h << 4) + m) << 6) + sec | 0x1000) & 0xffff      # ((hours*16+minutes)*64+seconds) with bit 12 set, as BuildStamp_GetTime

def stamp_diagnostic_buffer(buf, stamp):
    """DIAGNOSTIC: set the low half of SaveBlock.buildStamp (offset 0 of the save block) so an older save is not redirected to the last sanctum."""
    o = SAVEBLOCK_OFF; cur = int.from_bytes(buf[o:o + 4], 'little'); buf[o:o + 4] = ((cur & 0xffff0000) | stamp).to_bytes(4, 'little'); return cur

def rom_build_stamp(rom, addr):
    """Stamp the ROM writes into new saves: BuildStamp_GetTime() = (0x10000000 | ((h*16+m)*64+s) << 16) >> 16 from the first six ASCII digits hhmmss
    of the build-stamp resource (nm: Resource_BuildStamp). Matches the game's own computation (verified: digits 261130 -> 0x7ade)."""
    d = bytes(rom[addr - 0x08000000:addr - 0x08000000 + 6]).decode('ascii'); h, m, s = int(d[0:2]), int(d[2:4]), int(d[4:6])
    return (((0x80 << 21) | ((((h << 4) + m) << 6) + s) << 16) & 0xffffffff) >> 16

def stamp_diagnostic_buffer(buf, stamp):
    """DISPOSABLE COPIES ONLY: give a real save the current ROM's build stamp so Continue does not fall back to the last sanctum."""
    struct.pack_into('<I', buf, SAVEBLOCK_OFF, stamp)
