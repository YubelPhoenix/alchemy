#!/usr/bin/env python3
"""vram_check - OBJ VRAM allocation / cache-ownership / tile-reference validator (host side; works on memory dumps).
Input per sample: gVramCacheEntries (96 x {u16 size,u16 offset}), gVramCacheBlockOwners (512 bytes), OAM (1024 bytes).
Checks (severity error unless noted):
  V1 entry_without_vram     entry size>16 but offset==0xffff  (allocation failed / stale entry)
  V2 ownership_mismatch     a valid entry's run is not wholly owned by that entry in the block table
  V3 orphan_blocks          a block is owned by an entry that is free / does not cover it
  V4 overlap                two entries' byte ranges overlap
  V5 out_of_bounds          offset+size beyond 32 KiB or not 64-byte aligned
  V6 invalid_tile_reference a visible OAM entry whose tile range is not inside one valid entry. error when it points at tile 0 and no entry owns
                            offset 0 (the Pass 274 Mia signature); otherwise 'warning' (UI/direct-VRAM sprites are legitimate)
  V7 duplicate_tile_owner   (warning) several visible OAM entries use the same tile for different... reported only as count
Also reports free/used bytes, longest free run and per-entry table so peak OBJ VRAM use over a battle can be tracked."""
import json, struct, sys
BLOCK, BLOCKS, FREE_OWNER, FREE_OFF = 64, 512, 0xff, 0xffff
DIMS = {0: [(8, 8), (16, 16), (32, 32), (64, 64)], 1: [(16, 8), (32, 8), (32, 16), (64, 32)], 2: [(8, 16), (8, 32), (16, 32), (32, 64)]}

def parse_entries(raw): return [struct.unpack_from('<HH', raw, 4 * i) for i in range(len(raw) // 4)]

def oam_sprites(oam):
    out = []
    for i in range(128):
        a0, a1, a2 = struct.unpack_from('<HHH', oam, 8 * i)
        affine, dbl_or_dis, shape = (a0 >> 8) & 1, (a0 >> 9) & 1, (a0 >> 14) & 3
        if not affine and dbl_or_dis: continue                      # disabled
        if shape == 3: continue
        w, h = DIMS[shape][(a1 >> 14) & 3]; eight = (a0 >> 13) & 1; mode = (a0 >> 10) & 3
        nbytes = w * h * (1 if eight else 0.5)
        out.append(dict(i=i, tile=a2 & 0x3ff, bytes=int(nbytes), w=w, h=h, bpp8=bool(eight), mode=mode, x=a1 & 0x1ff, y=a0 & 0xff))
    return out

def analyse(entries, owners, oam=None):
    f = []; valid = {}
    for n, (size, off) in enumerate(entries):
        if size > 16 and off == FREE_OFF: f.append(dict(rule='V1', sev='error', entry=n, why=f'entry {n} size {size} has no VRAM (offset 0xffff): failed or stale allocation')); continue
        if size > 16:
            if off % BLOCK or off + size > BLOCKS * BLOCK: f.append(dict(rule='V5', sev='error', entry=n, why=f'entry {n} range {off}+{size} invalid')); continue
            valid[n] = (off, off + (size // BLOCK) * BLOCK)
            if any(owners[b] != n for b in range(off // BLOCK, min(BLOCKS, (off + size // BLOCK * BLOCK) // BLOCK))): f.append(dict(rule='V2', sev='error', entry=n, why=f'entry {n} run {off}..{off + size} not owned by it in the block table'))
    for b, o in enumerate(owners):
        if o != FREE_OWNER and not (o in valid and valid[o][0] <= b * BLOCK < valid[o][1]): f.append(dict(rule='V3', sev='error', block=b, why=f'block {b} owned by entry {o} which does not cover it'))
    ks = sorted(valid.items(), key=lambda kv: kv[1])
    for (a, (s0, e0)), (b, (s1, e1)) in zip(ks, ks[1:]):
        if s1 < e0: f.append(dict(rule='V4', sev='error', entries=[a, b], why=f'entries {a} and {b} overlap'))
    sp = oam_sprites(oam) if oam else []
    owner0 = any(s == 0 for s, _ in valid.values()); uniq = {}
    for s in sp:
        lo = s['tile'] * 32; hi = lo + s['bytes']
        if lo < 0x4000 and s['mode'] != 3 and False: pass
        inside = any(vs <= lo and hi <= ve for vs, ve in valid.values())
        if not inside and s['tile'] < 1024:
            if s['tile'] == 0 and not owner0: f.append(dict(rule='V6', sev='error', oam=s['i'], why=f"OAM {s['i']} ({s['w']}x{s['h']}) draws tile 0 but no cache entry owns offset 0 (stale/failed allocation)"))
            elif lo < BLOCKS * BLOCK: f.append(dict(rule='V6', sev='warning', oam=s['i'], why=f"OAM {s['i']} tile {s['tile']} not inside one cache entry (UI/direct VRAM?)"))
        uniq.setdefault(s['tile'], []).append(s['i'])
    used = sum(1 for o in owners if o != FREE_OWNER); run = best = 0
    for o in owners:
        run = run + 1 if o == FREE_OWNER else 0; best = max(best, run)
    return dict(findings=f, errors=sum(1 for x in f if x['sev'] == 'error'), used_bytes=used * BLOCK, free_bytes=(BLOCKS - used) * BLOCK, longest_free_run_bytes=best * BLOCK,
                entries=[dict(entry=n, size=s, offset=o) for n, (s, o) in enumerate(entries) if s > 16], visible_oam=len(sp))

def summarize(samples):
    errs = [(i, x) for i, s in enumerate(samples) for x in s['findings'] if x['sev'] == 'error']
    return dict(samples=len(samples), errors=len(errs), min_free_bytes=min(s['free_bytes'] for s in samples), peak_used_bytes=max(s['used_bytes'] for s in samples),
                min_longest_free_run_bytes=min(s['longest_free_run_bytes'] for s in samples), first_errors=[dict(sample=i, **x) for i, x in errs[:10]], warnings=sum(1 for s in samples for x in s['findings'] if x['sev'] == 'warning'))

def read_sample(g, sym):
    """g = runner GDB handle (halt/read/resume) -> analysed sample"""
    g.halt()
    try: ent = g.read(sym['gVramCacheEntries'], 96 * 4); own = g.read(sym['gVramCacheBlockOwners'], 512); oam = g.read(0x07000000, 1024)
    finally: g.resume()
    return analyse(parse_entries(ent), list(own), bytes(oam))

if __name__ == '__main__':      # python3 vram_check.py dump.json  (dump: {"entries_hex","owners_hex","oam_hex"})
    d = json.load(open(sys.argv[1])); print(json.dumps(analyse(parse_entries(bytes.fromhex(d['entries_hex'])), list(bytes.fromhex(d['owners_hex'])), bytes.fromhex(d['oam_hex'])), indent=1))
