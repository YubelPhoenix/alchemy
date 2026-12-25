#!/usr/bin/env python3
"""Headroom of each far-call bank of the main image (rom_main_NN), from the linked ELF.

    bank_headroom.py games/tbs/main.ld out/tbs-en/tbs-en.elf [--edition EN] [--warn 0x400]

A bank runs from its ABSOLUTE() start in main.ld to the next bank's start; its end is the highest
address+size of any symbol linked into it. Prints used/free per bank and marks those under --warn
(default 1 KB) as TIGHT; exits 1 only if a bank overruns the next one's start (the link would
normally refuse that already). Reporting tool for the nearly full battle bank (rom_main_07) and the map bank (rom_main_01,
field/maps.c and field/world_map_resources.c). The official build runs it with --annotate.
"""
import argparse, re, subprocess, sys

ap = argparse.ArgumentParser(); ap.add_argument('ld'); ap.add_argument('elf')
ap.add_argument('--edition', default='EN'); ap.add_argument('--warn', default='0x400')
ap.add_argument('--annotate', action='store_true', help='also print GitHub Actions warnings for TIGHT and OVERRUN banks')
a = ap.parse_args(); warn = int(a.warn, 0)
text = open(a.ld).read()
starts = []
for m in re.finditer(r'\. = ABSOLUTE\((.*?)\);\s*INCLUDE "(rom_main_\d+)\.ld"', text, re.S):
    expr, name = m[1], m[2]
    vals = re.findall(r'(?:DEFINED\(TBS_EDITION_(\w+)\)[^?]*\?\s*)?(0x[0-9a-fA-F]+)', expr)
    pick = next((int(v, 16) for e, v in vals if e == a.edition), int(vals[-1][1], 16))
    starts.append((pick, name))
starts.sort()
out = subprocess.run(['arm-none-eabi-nm', '-S', '--numeric-sort', a.elf], capture_output=True, text=True, check=True).stdout
ends = {}
for line in out.splitlines():
    p = line.split()
    if len(p) < 4: continue
    addr, size = int(p[0], 16), int(p[1], 16)
    for k, (s, name) in enumerate(starts):
        nxt = starts[k + 1][0] if k + 1 < len(starts) else None
        if s <= addr and (nxt is None or addr < nxt):
            ends[name] = max(ends.get(name, s), addr + size)
bad = 0
for k, (s, name) in enumerate(starts[:-1]):
    nxt = starts[k + 1][0]; end = ends.get(name, s); free = nxt - end
    flag = 'OVERRUN' if free < 0 else 'TIGHT' if free < warn else ''
    bad |= free < 0
    print(f'{name}: {s:#010x}-{nxt:#010x}  used {end - s:#7x}  free {free:#7x} ({free} bytes) {flag}')
    if a.annotate and flag:
        print(f'::warning title=ROM bank {name} {flag}::{name} has {free} bytes free of {nxt - s}; '
              'code or tables added to it can stop the link ("cannot move location counter backwards")')
sys.exit(1 if bad else 0)
