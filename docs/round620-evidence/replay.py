#!/usr/bin/env python3
"""Dunrath below/surface departure regression, seeded native input only."""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import struct
import sys

sys.path[:0] = ['tools/ashfall_devkit/runner', 'tools/qa/collision']
import save_patch as sp
from ashfall_runner import Run
from lighting_clock_trace import TAG


def run(case, root, kit, rom, elf):
    name, template, below, clock = case
    out = root / name
    out.mkdir(parents=True, exist_ok=False)
    data = json.loads(Path(template).read_text())
    if 'scenario' in data:
        sc = dict(start=data['start'], steps=[s['step'] for s in data['steps']])
    else:
        sc = dict(start=data['start'], steps=data['steps'])
    if name == 'below-cinematic':
        sc['steps'] = sc['steps'][:9] + [{'wait': 0.5}]
    sc['name'] = 'R620 Dunrath ' + name
    start = sc['start']
    world_flags = ['0xea0', '0xea1', '0xea4', '0x9a7']
    start['flags'] = list(dict.fromkeys(start.get('flags', []) + (world_flags if below else [])))
    start['clear'] = list(dict.fromkeys(start.get('clear', []) + ([] if below else world_flags)))
    sav = sp.Sav((kit / 'qa/pass247/original.sav').read_bytes())
    buf = sav.buffer(0)
    struct.pack_into('<I', buf, sp.SAVEBLOCK_OFF + 8, TAG | clock)
    sav.store(0, buf)
    seed = out / 'seed.sav'
    seed.write_bytes(sav.d)
    (out / 'scenario.json').write_text(json.dumps(sc, indent=2) + '\n')
    r = Run(sc, str(rom), str(elf), '/tmp', out, seed, 'headless', host=str(kit / 'mgba-headless/mgba_host'))
    ok = r.go()
    return {'name': name, 'ok': ok, 'error': r.rep.get('error'), 'steps': len(sc['steps']), 'last_completed': r.rep.get('last_completed'), 'below': below, 'clock': clock, 'rom_sha256': r.rep.get('rom_sha256')}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('kit', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('rom', type=Path)
    p.add_argument('elf', type=Path)
    p.add_argument('--baseline', action='store_true')
    args = p.parse_args()
    t = 'docs/round498-evidence/'
    cases = [('below-old-day', t+'day-report.json', True, 20000)] if args.baseline else [
        ('below-day', t+'dusk-report.json', True, 20000),
        ('below-cinematic', t+'dusk-report.json', True, 20000),
        ('below-night', t+'dusk-report.json', True, 90000),
        ('below-connected', t+'connected-report.json', True, 20000),
        ('surface-day', t+'day-report.json', False, 20000),
        ('surface-dusk', t+'dusk-report.json', False, 72000),
        ('below-record', 'docs/round545-evidence/legacy-report.json', True, 20000),
        ('below-move', 'docs/round545-evidence/puzzle4-report.json', True, 20000),
        ('below-gate', 'docs/round591-evidence/gate/scenario.json', True, 20000),
    ]
    args.out.mkdir(parents=True, exist_ok=True)
    results = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(run, case, args.out, args.kit, args.rom, args.elf) for case in cases]
        for f in futures:
            result = f.result()
            results.append(result)
            print(result, flush=True)
    (args.out / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
    return not all(r['ok'] for r in results)


if __name__ == '__main__':
    raise SystemExit(main())
