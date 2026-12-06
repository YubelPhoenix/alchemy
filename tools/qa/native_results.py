#!/usr/bin/env python3
"""Collect native runner results from evidence directories. Never infers a pass.

    native_results.py DIR [DIR ...] [--json]

A native run leaves some of: <name>/report.json (ok, status, error, start.mode),
<name>.exit (the runner's exit code) and native-report-index.json (report_index
with result_fields, exit_codes). Older evidence leaves summary.txt
('<label> ... exit N') and verdict.md. All are read; a run counts as passed only
when every source that mentions it says so. A run with a report and no exit code,
or an exit code and no report, is 'incomplete': listed, never counted as a pass. A run that
started from a patched save (start.mode != 'natural') is diagnostic evidence only.

Exit status: 1 if any run failed, else 0 (2 if no run was found).
"""
import argparse
import json
import re
import sys
from pathlib import Path

FAIL_LINE = re.compile(r'exit [1-9]|\bFAIL\b|\bfailed\b', re.I)


def _run(runs, name):
    return runs.setdefault(name, dict(name=name, scenario=None, ok=None, status=None, error=None,
                                      exit=None, mode=None, sources=[]))


def _apply_result(run, fields, source):
    run['sources'].append(source)
    if fields.get('scenario'):
        run['scenario'] = fields['scenario']
    ok = fields.get('ok')
    if ok is not None:
        run['ok'] = bool(ok) if run['ok'] is None else (run['ok'] and bool(ok))
    if fields.get('status'):
        if run['status'] in (None, 'passed') or fields['status'] != 'passed':
            run['status'] = fields['status']
    if fields.get('error'):
        run['error'] = fields['error']
    mode = (fields.get('start') or {}).get('mode') or fields.get('mode')
    if mode:
        run['mode'] = mode


def _apply_exit(run, code, source):
    run['sources'].append(source)
    try:
        code = int(str(code).strip().split()[0])
    except (ValueError, IndexError):
        code = None
    run['exit'] = code if run['exit'] in (None, 0) else run['exit']


def collect(dirs):
    """Return (runs, legacy): runs keyed by name; legacy = summary/verdict files with failure lines."""
    runs, legacy = {}, []
    for d in map(Path, dirs):
        if d.is_file() and d.name == 'native-report-index.json':
            files = [d]
        else:
            files = sorted(d.rglob('native-report-index.json')) if d.is_dir() else []
        for idx in files:
            data = json.loads(idx.read_text())
            for r in data.get('report_index', []):
                name = r['path'].split('/report.json')[0]
                f = dict(r.get('result_fields') or {}, scenario=r.get('scenario'))
                _apply_result(_run(runs, name), f, str(idx))
            for e in data.get('exit_codes', []):
                _apply_exit(_run(runs, e['path'][:-5] if e['path'].endswith('.exit') else e['path']), e['exit'], str(idx))
        if not d.is_dir():
            continue
        for rep in sorted(d.rglob('report.json')):
            try:
                data = json.loads(rep.read_text())
            except (ValueError, OSError) as exc:
                _run(runs, str(rep.parent.relative_to(d)))['error'] = f'unreadable report: {exc}'
                continue
            if 'ok' not in data and 'status' not in data:
                continue
            _apply_result(_run(runs, str(rep.parent.relative_to(d))), data, str(rep))
        for ex in sorted(d.rglob('*.exit')):
            _apply_exit(_run(runs, str(ex.relative_to(d))[:-5]), ex.read_text(), str(ex))
        for f in sorted(d.rglob('summary.txt')) + sorted(d.rglob('verdict.md')):
            bad = [l for l in f.read_text(errors='replace').splitlines() if FAIL_LINE.search(l)]
            legacy.append(dict(file=str(f), failed=bad))
    for run in runs.values():
        run['outcome'] = outcome(run)
        run['natural'] = run['mode'] == 'natural'
        run['sources'] = sorted(set(run['sources']))
    return runs, legacy


def outcome(run):
    failed = run['ok'] is False or (run['status'] not in (None, 'passed')) or (run['exit'] not in (None, 0))
    if failed:
        return 'failed'
    if run['ok'] is True and run['exit'] == 0:
        return 'passed'
    return 'incomplete'


def summary(runs, legacy):
    by = {k: sorted(n for n, r in runs.items() if r['outcome'] == k) for k in ('passed', 'failed', 'incomplete')}
    return dict(total=len(runs), passed=len(by['passed']), failed=by['failed'], incomplete=by['incomplete'],
                natural_passes=sorted(n for n in by['passed'] if runs[n]['natural']),
                legacy_failures=[x for x in legacy if x['failed']], legacy_files=len(legacy))


def describe(run):
    bits = [run['outcome']]
    if run['exit'] is not None:
        bits.append(f'exit {run["exit"]}')
    if run['status']:
        bits.append(f'status {run["status"]}')
    if run['error']:
        bits.append(run['error'])
    bits.append('natural' if run['natural'] else f'{run["mode"] or "unknown start"} (diagnostic only)')
    return '; '.join(bits)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('dirs', nargs='+')
    p.add_argument('--json', action='store_true')
    a = p.parse_args(argv)
    runs, legacy = collect(a.dirs)
    s = summary(runs, legacy)
    if a.json:
        print(json.dumps(dict(summary=s, runs=runs), indent=1))
    else:
        print(f'{s["total"]} native runs: {s["passed"]} passed, {len(s["failed"])} failed, '
              f'{len(s["incomplete"])} incomplete; {len(s["natural_passes"])} natural passes; '
              f'{len(s["legacy_failures"])} legacy files with failures')
        for n in s['failed'] + s['incomplete']:
            print(f'  {n}: {describe(runs[n])}')
        for x in s['legacy_failures']:
            print(f'  {x["file"]}: {"; ".join(x["failed"])}')
    if not runs and not legacy:
        return 2
    return 1 if s['failed'] or s['legacy_failures'] else 0


if __name__ == '__main__':
    sys.exit(main())
