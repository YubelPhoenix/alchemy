#!/usr/bin/env python3
"""Check compiled scene actor-template budgets against the native engine.

Reads ELF32 little-endian symbols and bytes from linked overlays (not source row
counts, which can miss macro expansions). Source definitions identify the tables.
Conditional rows still consume placed IDs. Report conservative pool pressure,
not measured simultaneous live actors; camera, effects and dynamic actors are
not included. Run on the same source and ELF build, never mixed snapshots.
"""
import argparse
import json
import re
import struct
from pathlib import Path


def constants(root):
    scene = (root / 'games/tbs/include/scene_tables.h').read_text()
    work = (root / 'games/tbs/include/field/field_work.h').read_text()
    field = (root / 'games/tbs/src/field/field_internal.h').read_text()
    def number(pattern, text):
        return int(re.search(pattern, text).group(1))
    return (number(r'ACTOR_FIRST_PLACED\s*=\s*(\d+)', scene),
            number(r'#define\s+ACTOR_ID_COUNT\s+(\d+)', work),
            number(r'ACTOR_COUNT\s*=\s*(\d+)', field),
            number(r'sizeof\(struct ActorTemplate\)\s*==\s*(\d+)', scene))


def source_tables(root):
    names = set()
    for p in (root / 'games/tbs/src/scene').rglob('*'):
        if p.suffix not in ('.c', '.h', '.inc'):
            continue
        text = re.sub(r'/\*.*?\*/|//[^\n]*', '', p.read_text(errors='replace'), flags=re.S)
        names.update(re.findall(r'\bstruct\s+ActorTemplate\s+(\w+)\s*\[[^\]]*\]\s*=\s*\{', text))
    return names


def elf_objects(path, names):
    data = path.read_bytes()
    if data[:7] != b'\x7fELF\x01\x01\x01':
        raise ValueError(f'{path}: expected little-endian ELF32')
    header = struct.unpack_from('<16sHHIIIIIHHHHHH', data)
    shoff, shentsize, shnum = header[6], header[11], header[12]
    if shentsize != 40 or not shnum:
        raise ValueError(f'{path}: unsupported section table')
    sections = [struct.unpack_from('<10I', data, shoff+i*shentsize) for i in range(shnum)]
    for section in sections:
        if section[1] != 2:  # SHT_SYMTAB
            continue
        _, _, _, _, off, size, link, _, _, entsize = section
        if entsize != 16:
            raise ValueError(f'{path}: unsupported symbol entry')
        strings = sections[link]
        strings = data[strings[4]:strings[4]+strings[5]]
        for i in range(off, off+size, entsize):
            name_off, addr, length, info, _, index = struct.unpack_from('<IIIBBH', data, i)
            if info & 15 != 1 or not 0 < index < len(sections) or not length:
                continue
            name = strings[name_off:strings.index(b'\0', name_off)].decode(errors='replace')
            # Old GCC may append a numeric suffix to static local names.
            canonical = re.sub(r'\.\d+$', '', name)
            if canonical not in names:
                continue
            target = sections[index]
            if target[1] != 1:  # SHT_PROGBITS
                raise ValueError(f'{path}: {name} has no initialized table data')
            delta = addr-target[3]
            if delta < 0 or delta+length > target[5]:
                raise ValueError(f'{path}: {name} outside section')
            start = target[4]+delta
            yield canonical, name, data[start:start+length]


def inspect_table(raw, first, logical, pool, stride, warn=48):
    if stride < 2 or not raw or len(raw) % stride:
        raise ValueError('invalid actor table byte length')
    sprites = [struct.unpack_from('<h', raw, i)[0] for i in range(0, len(raw), stride)]
    if -1 not in sprites:
        raise ValueError('missing terminal row')
    end = sprites.index(-1)
    trailing = len(sprites)-end-1
    sprites = sprites[:end]
    if any(s < 0 or s > 0x2705 for s in sprites):
        raise ValueError('unsupported sprite ID')
    placed = sum(s >= first for s in sprites)
    # Reserve all native character IDs, even if the actual party is smaller.
    # This is a conservative estimate, not a proven live-object requirement.
    reserve = pool-first-placed
    logical_free = logical-first-placed
    status = ('error' if logical_free < 0 else 'warning' if placed >= warn or reserve <= 0 else 'ok')
    return dict(rows=len(sprites), placed=placed, party_rows=len(sprites)-placed,
                trailing_rows=trailing,
                logical_free=logical_free, conservative_pool_free=reserve, status=status)


def audit(root, overlay_dir, warn=48):
    first, logical, pool, stride = constants(root)
    names = source_tables(root)
    rows, errors, seen = [], [], set()
    overlays = sorted(p for p in overlay_dir.glob('*.elf') if not p.name.endswith('.symbols.elf'))
    if not overlays:
        raise ValueError('no linked overlay ELFs found')
    for path in overlays:
        for canonical, name, raw in elf_objects(path, names):
            seen.add(canonical)
            try:
                row = inspect_table(raw, first, logical, pool, stride, warn)
                rows.append(dict(overlay=path.stem, table=name, **row))
            except ValueError as e:
                errors.append(f'{path.stem}:{name}: {e}')
    missing = sorted(names-seen)
    if not rows:
        errors.append('no compiled actor tables found')
    if missing:
        errors.append('source table names unresolved; review build configuration or stale ELF')
    return dict(logical_ids=logical, object_pool=pool, first_placed=first,
                row_bytes=stride, warning_placed=warn, overlays=len(overlays),
                source_names=len(names), unmatched_source_names=missing,
                errors=errors, tables=sorted(rows,key=lambda r:(-r['placed'],r['table'])))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--overlays',type=Path)
    p.add_argument('--warn',type=int,default=48)
    p.add_argument('--json',type=Path)
    a=p.parse_args()
    r=audit(a.root,a.overlays or a.root/'out/tbs-en/overlays',a.warn)
    if a.json:
        a.json.write_text(json.dumps(r,indent=2)+'\n')
    for row in r['tables']:
        if row['status']!='ok' or row['trailing_rows']:
            print(f"{row['status'].upper()} {row['overlay']} {row['table']}: {row['placed']} placed, {row['logical_free']} logical IDs free, {row['conservative_pool_free']} conservative pool slots free; {row['trailing_rows']} rows after first terminator")
    for err in r['errors']:
        print('ERROR',err)
    print(f"{len(r['tables'])} compiled tables, {len(r['unmatched_source_names'])} unmatched source names, {len(r['errors'])} parse errors")
    if r['unmatched_source_names']:
        print('UNRESOLVED:', ', '.join(r['unmatched_source_names']))
    return int(bool(r['errors'] or any(row['status']=='error' for row in r['tables'])))


if __name__=='__main__':
    raise SystemExit(main())
