#!/usr/bin/env python3
"""Campaignforge milestone 1, step 1: time the same native scenarios on the current Qt/Xvfb runner and on the
headless libmgba backend, then the headless runs all at once. Writes bench.json and bench.md.

    campaignforge_bench.py --rom ROM --elf ELF --appimage DIR --out DIR SCENARIO [SCENARIO...]

Both backends run the same scenario files through ashfall_runner.py: ordinary key input, natural or declared
diagnostic starts exactly as the scenario says, the runner's own pass/fail. Nothing here changes a scenario or
judges a result; a run that fails is kept and reported as failed. Times are wall-clock on the CI runner.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(name, backend, a, tag):
    out = Path(a.out) / tag / name
    out.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, str(HERE / 'ashfall_runner.py'), str(HERE / 'scenarios' / f'{name}.json'), '--rom', a.rom,
           '--elf', a.elf, '--appimage', a.appimage, '--out', str(out), '--backend', backend]
    t = time.monotonic()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=a.timeout)
    dt = time.monotonic() - t
    (out / 'runner.log').write_text(p.stdout + '\n--- stderr ---\n' + p.stderr)
    rep = next(out.rglob('report.json'), None)
    r = json.loads(rep.read_text()) if rep else {}
    status = r.get('status')
    # What the run actually did, so a fast pass can be checked: last state, steps done, failure text.
    last = (r.get('last_completed') or {}).get('state') or {}
    row = dict(scenario=name, backend=backend, mode=tag, seconds=round(dt, 1), exit=p.returncode, status=status,
               steps=len(r.get('steps', []) or []), last_state={k: last[k] for k in list(last)[:12]},
               failure=(r.get('error') or '')[:400])
    if p.returncode != 0:
        row['log_tail'] = (p.stdout + p.stderr)[-1200:]
    return row


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--rom', required=True); ap.add_argument('--elf', required=True); ap.add_argument('--appimage', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--timeout', type=int, default=1800)
    ap.add_argument('scenarios', nargs='+')
    a = ap.parse_args(argv)
    rows = []
    for backend in ('qt', 'headless'):
        for n in a.scenarios:
            try:
                rows.append(run(n, backend, a, f'{backend}-serial'))
            except subprocess.TimeoutExpired:
                rows.append(dict(scenario=n, backend=backend, mode=f'{backend}-serial', seconds=a.timeout, exit='timeout', status=None))
            print(json.dumps(rows[-1]), flush=True)
    t = time.monotonic()
    with ThreadPoolExecutor(len(a.scenarios)) as ex:
        par = list(ex.map(lambda n: run(n, 'headless', a, 'headless-parallel'), a.scenarios))
    wall = round(time.monotonic() - t, 1)
    rows += par
    for r in par:
        print(json.dumps(r), flush=True)
    total = {m: round(sum(r['seconds'] for r in rows if r['mode'] == m), 1) for m in ('qt-serial', 'headless-serial')}
    res = dict(rom=a.rom, scenarios=a.scenarios, runs=rows, serial_total=total, headless_parallel_wall=wall,
               note='wall-clock on the CI runner; pass/fail is the runner\'s own report status')
    Path(a.out, 'bench.json').write_text(json.dumps(res, indent=1))
    md = ['| scenario | Qt/Xvfb s | status | headless s | status |', '|---|---|---|---|---|']
    for n in a.scenarios:
        q = next(r for r in rows if r['scenario'] == n and r['mode'] == 'qt-serial')
        h = next(r for r in rows if r['scenario'] == n and r['mode'] == 'headless-serial')
        md.append(f"| {n} | {q['seconds']} | {q['status'] or q['exit']} | {h['seconds']} | {h['status'] or h['exit']} |")
    md.append(f"\nSerial totals: Qt {total['qt-serial']} s, headless {total['headless-serial']} s. "
              f"All headless at once: {wall} s wall.")
    Path(a.out, 'bench.md').write_text('\n'.join(md) + '\n')
    print('\n'.join(md))
    return 0 if all(r['exit'] == 0 for r in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
