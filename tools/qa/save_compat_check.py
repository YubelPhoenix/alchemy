#!/usr/bin/env python3
"""Cartridge-save compatibility check between two builds (static, from their ELF symbols). Emulator save states are NEVER assumed compatible.
usage: save_compat_check.py OLD.elf NEW.elf [--old-flags OLD_flags.h --new-flags NEW_flags.h] [--json out]
Saves store: scene ids (absolute SceneId_* symbol values = scene-table rows), restartScene, flags (12-bit ids), gSaveBlock layout, actor snapshot.
ERROR (would corrupt or misroute an old save): any SceneId_* value changed or removed; gSaveBlock/gActorSnapshot size changed; a flag value moved/removed.
INFO: new scenes (appended), build stamp differs (the game then resumes at the restart point by design).
Missing/unreadable ELF or no SceneId_ symbols = ERROR (fail closed)."""
import argparse, json, re, subprocess, sys
from pathlib import Path
def nm(elf, tool=None):
    """Pure-Python ELF32-LE symbol reader (no binutils needed; works on Windows). Returns {name: (value, size)}."""
    import struct
    try: d = Path(elf).read_bytes()
    except OSError as x: raise SystemExit(f'cannot read {elf}: {x}')
    if d[:4] != b'\x7fELF' or d[4] != 1 or d[5] != 1: raise SystemExit(f'{elf} is not a 32-bit little-endian ELF')
    shoff, = struct.unpack_from('<I', d, 0x20); shentsize, shnum = struct.unpack_from('<HH', d, 0x2e)
    secs = [struct.unpack_from('<IIIIIIIIII', d, shoff + i * shentsize) for i in range(shnum)]
    out = {}
    for name, typ, flg, addr, off, size, link, info, align, ent in secs:
        if typ != 2: continue                                    # SHT_SYMTAB
        stroff = secs[link][4]
        for j in range(size // 16):
            nm_, val, sz, inf, oth, shndx = struct.unpack_from('<IIIBBH', d, off + j * 16)
            if shndx == 0: continue
            end = d.index(b'\0', stroff + nm_); out[d[stroff + nm_:end].decode('latin1')] = (val, sz)
    if not out: raise SystemExit(f'no symbol table in {elf}')
    return out
def flags(p):
    return {n: int(v, 0) for n, v in re.findall(r'^#define\s+(FLAG_\w+)\s+\(?\s*(0x[0-9a-fA-F]+|\d+)\b', Path(p).read_text(errors='replace'), re.M)}

SAVE_STRUCTS = ('SaveBlock', 'SaveFileSummary', 'SaveSectorHeader', 'SaveWork', 'ActorSnapshot', 'Actor')
HEADERS = ('save.h', 'save_block.h', 'actor.h')
ASSERT = re.compile(r'STATIC_ASSERT\(\s*(offsetof|sizeof)\(\s*struct\s+(\w+)\s*(?:,\s*(\w+))?\s*\)\s*==\s*([^)]+?)\s*\)')
def struct_info(tree):
    """Internal layout facts for save-relevant structs: every STATIC_ASSERT offsetof/sizeof AND the normalised field list of each struct body
    (a field added in the middle shifts later offsets even where no assert exists)."""
    inc = Path(tree) / 'games/tbs/include'; asserts = {}; bodies = {}
    for h in HEADERS:
        p = inc / h
        if not p.exists(): raise SystemExit(f'missing header {p}')
        t = re.sub(r'/\*.*?\*/|//[^\n]*', '', p.read_text(errors='replace'), flags=re.S)
        for kind, st, field, val in ASSERT.findall(t):
            if st in SAVE_STRUCTS: asserts[(st, field or 'sizeof')] = ' '.join(val.split())
        for st in SAVE_STRUCTS:
            m = re.search(r'struct\s+' + st + r'\s*\{(.*?)\n\};', t, re.S)
            if m: bodies[st] = [' '.join(x.split()) for x in m.group(1).split(';') if x.strip()]
    return asserts, bodies
def compare_structs(old, new, e, i):
    oa, ob = struct_info(old); na, nb = struct_info(new)
    if not oa: e.append('no save-structure asserts found in the old tree (wrong tree?)')
    for k, v in oa.items():
        if k not in na: e.append(f'layout assert removed: struct {k[0]}.{k[1]} (was {v}); cannot prove the offset is unchanged')
        elif na[k] != v: e.append(f'layout changed: struct {k[0]}.{k[1]} {v} -> {na[k]}')
    for st, fields in ob.items():
        nf = nb.get(st)
        if nf is None: e.append(f'struct {st} body not found in the new tree')
        elif nf[:len(fields)] != fields: e.append(f'struct {st}: existing fields changed/reordered/removed before any appended field (offsets shift)')
        elif len(nf) > len(fields): i.append(f'struct {st}: {len(nf) - len(fields)} field(s) appended at the end (check the total size assert)')
    i.append(f'{len(oa)} layout asserts compared')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('old'); ap.add_argument('new'); ap.add_argument('--old-flags'); ap.add_argument('--new-flags'); ap.add_argument('--old-tree'); ap.add_argument('--new-tree'); ap.add_argument('--json'); a = ap.parse_args()
    o, n = nm(a.old), nm(a.new); e = []; i = []
    os_, ns = {k: v[0] for k, v in o.items() if k.startswith('SceneId_') and k != 'SceneId_Count'}, {k: v[0] for k, v in n.items() if k.startswith('SceneId_') and k != 'SceneId_Count'}
    if not os_ or not ns: e.append('no SceneId_ symbols found (wrong ELF?)')
    for k, v in os_.items():
        if k not in ns: e.append(f'scene removed: {k} (was {v:#x}); saves in it would be misrouted')
        elif ns[k] != v: e.append(f'scene id moved: {k} {v:#x} -> {ns[k]:#x}; old saves point at the wrong scene')
    added = sorted(set(ns) - set(os_)); i.append(f'{len(added)} new scene ids (safe if appended)')
    inter = [k for k in added if os_ and ns[k] < max(os_.values())]
    if inter: e.append(f'new scene ids inserted below the old maximum (reorder risk): {inter[:5]}')
    for sym in ('gSaveBlock', 'gActorSnapshot', 'gSaveBuffer'):
        if sym in o and sym in n:
            if o[sym][1] != n[sym][1] and (o[sym][1] and n[sym][1]): e.append(f'{sym} size changed {o[sym][1]:#x} -> {n[sym][1]:#x}: save layout changed')
            if o[sym][0] != n[sym][0]: i.append(f'{sym} address moved {o[sym][0]:#x} -> {n[sym][0]:#x} (fine: RAM, not stored)')
        elif sym in o or sym in n: e.append(f'{sym} present in only one build')
    if a.old_flags and a.new_flags:
        of, nf = flags(a.old_flags), flags(a.new_flags)
        for k, v in of.items():
            if k not in nf: e.append(f'flag removed: {k}={v:#x}')
            elif nf[k] != v: e.append(f'flag moved: {k} {v:#x} -> {nf[k]:#x}')
        i.append(f'{len(set(nf) - set(of))} new named flags')
    if a.old_tree and a.new_tree: compare_structs(a.old_tree, a.new_tree, e, i)
    rep = dict(old=str(a.old), new=str(a.new), errors=e, info=i, compatible=not e)
    print(json.dumps(rep, indent=1)); 
    if a.json: Path(a.json).write_text(json.dumps(rep, indent=1))
    sys.exit(1 if e else 0)
if __name__ == '__main__': main()
