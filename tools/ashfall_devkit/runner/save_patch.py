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
        c = [(cnt, i) for i, r, ck, cnt in self.sectors() if r == rec and cnt > 0 and self._ok(i)]
        if not c: raise KeyError(f'no valid sector for record {rec}')
        return max(c, key=lambda x: (x[0], -x[1]))[1]  # native scan keeps earlier sector on ties
    def _sum(self, i):
        p = i * SECTOR + HDR; return sum(self.d[p:p + SUM_BYTES]) & 0xffff
    def _ok(self, i): return self._sum(i) == struct.unpack_from('<H', self.d, i * SECTOR + 8)[0]
    def buffer(self, f):
        if type(f) is not int or not 0 <= f < 3: raise ValueError('invalid save file index')
        return bytearray(self.d[self.sector_of(f) * SECTOR + HDR:][:PAY] + self.d[self.sector_of(f + 3) * SECTOR + HDR:][:PAY])
    def store(self, f, buf):
        if type(f) is not int or not 0 <= f < 3: raise ValueError('invalid save file index')
        if len(buf) != 2 * PAY: raise ValueError('invalid save buffer size')
        # Resolve BOTH records before changing either. A missing second half
        # must not leave the in-memory diagnostic image partially patched.
        sectors = [self.sector_of(rec) for rec in (f, f + 3)]
        for k, i in enumerate(sectors):
            p = i * SECTOR + HDR
            self.d[p:p + PAY] = buf[k * PAY:(k + 1) * PAY]
            struct.pack_into('<H', self.d, i * SECTOR + 8, self._sum(i))
def native_write_receipt(before, after, slot=0):
    """Prove both selected flash records advanced after one native Save.

    This is cartridge-write evidence, not proof of natural progression. The
    engine resets counters from 65000 to 1 after invalidating the high copy.
    An erased cartridge is allowed; an unchanged or partial write is not.
    """
    import hashlib
    if type(slot) is not int or not 0 <= slot < 3:
        raise ValueError('invalid save file index')
    if len(before) != 16 * SECTOR or len(after) != 16 * SECTOR:
        raise ValueError('native receipt requires exact 64 KiB flash images')
    old, new = Sav(before), Sav(after)
    records = []
    for record in (slot, slot + 3):
        def chosen(sav):
            try: i = sav.sector_of(record)
            except KeyError: return None
            return i, struct.unpack_from('<H', sav.d, i * SECTOR + 10)[0]
        a, b = chosen(old), chosen(new)
        expected = 1 if a is None or a[1] == 65000 else a[1] + 1
        if b is None or b[1] != expected or not 1 <= b[1] <= 65000:
            raise ValueError(f'native save record {record} did not advance: {a} -> {b}, expected {expected}')
        records.append(dict(record=record, before=a, after=b))
    return dict(slot=slot, before_sha256=hashlib.sha256(before).hexdigest(),
                after_sha256=hashlib.sha256(after).hexdigest(), records=records)


def flag_offset(n):
    if type(n) is not int or not 0 <= n < 4096: raise ValueError('flag outside persisted 12-bit range')
    return FLAGS_OFF + (n >> 3)
def flag_get(buf, n): return (buf[flag_offset(n)] >> (n & 7)) & 1
def flag_put(buf, n, v):
    i = flag_offset(n); b = 1 << (n & 7); buf[i] = (buf[i] | b) if v else (buf[i] & ~b & 0xff)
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
def diagnostic_battle_seed(buf, start):
    """Seed an explicit diagnostic result and/or injury before native Continue.

    Existing injury scenarios default to unit 0. Explicit units must be
    distinct, recruited characters; never touch the caller's cartridge.
    """
    result = start.get('sequence_result')
    if 'sequence_result' in start and (type(result) is not int or
                                       result not in (-1, 0, 1, 2, 3, 4, 5, 6, 999)):
        raise ValueError('invalid diagnostic battle result')
    injury = start.get('injure')
    if injury is not None:
        units = injury.get('units', [0])
        if (not isinstance(units, list) or not units or
                any(type(u) is not int or not 0 <= u < 8 for u in units) or
                len(set(units)) != len(units)):
            raise ValueError('invalid diagnostic injury units')
        if 'units' in injury and any(not flag_get(buf, u) for u in units):
            raise ValueError('diagnostic injury requires recruited units')
        values = (injury['hp'], injury['pp'], injury.get('gauge_hp', 0x1800),
                  injury.get('gauge_pp', 0x1000))
        if any(type(v) is not int or not 0 <= v <= 0x7fff for v in values):
            raise ValueError('invalid diagnostic injury values')
    if result is not None:
        struct.pack_into('<h', buf, SAVEBLOCK_OFF + 0x236, result)
    if injury is not None:
        for u in units:
            off = SAVEBLOCK_OFF + 0x2c0 + 0x14c * u
            struct.pack_into('<hh', buf, off + 0x14, *values[2:])
            struct.pack_into('<hh', buf, off + 0x38, *values[:2])


def rom_build_stamp(rom, resource_address):
    """Replicate native BuildStamp_GetTime for a non-debug ROM.

    Despite its historical name, the function reads the FIRST six digits
    of the twelve-digit build resource (YYMMDD in the Ashfall build).
    The linked resource address must belong to this exact ROM/ELF pair.
    """
    off = resource_address - 0x08000000
    if not 0 <= off <= len(rom) - 13:
        raise ValueError('BuildStamp resource outside ROM')
    digits = rom[off:off + 12]
    if len(digits) != 12 or not digits.isdigit() or rom[off + 12] not in (0, 10):
        raise ValueError('ROM BuildStamp resource is not twelve ASCII digits')
    a, b, c = (int(digits[i:i + 2]) for i in (0, 2, 4))
    return ((((a << 4) + b) << 6) + c | 0x1000) & 0xffff


def stamp_diagnostic_buffer(buf, stamp):
    """Only for newly generated diagnostic fixtures, NEVER player saves.

    SaveBlock.buildStamp is at +0; SaveFileSummary.frames is at +0x36
    relative to the record header (payload +0x26). Update the native
    summary checksum too. Sav.store then updates both sector checksums.
    """
    if len(buf) != 2 * PAY or not 0 <= stamp <= 0xffff:
        raise ValueError('Invalid diagnostic buffer or build stamp')
    previous = struct.unpack_from('<I', buf, SAVEBLOCK_OFF)[0]
    struct.pack_into('<I', buf, SAVEBLOCK_OFF, stamp)
    struct.pack_into('<H', buf, 0x26, stamp)
    struct.pack_into('<I', buf, 0x2c, sum(struct.unpack_from('<968I', buf, FLAGS_OFF)) & 0xffffffff)
    return previous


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
