#!/usr/bin/env python3
"""Campaignforge evidence registration: index every runner and chain report under a folder against the master
tracker's assignments, without editing the tracker.

    python3 evidence_register.py RUNS_DIR [--tracker docs/ashfall-master-tracker.json] [--out DIR]

Writes OUT/evidence-index.json and OUT/evidence-index.md (default OUT = RUNS_DIR). Each record keeps what a reader
needs to judge it: scenario, status (failures are kept, never dropped), the kind of start (natural, existing
save, diagnostic), whether the inputs were live or a replayed route, ROM/ELF/scenario/route hashes, the
checkpoints a chain kept, screenshots, the error and its kind. A record belongs to an assignment when the
scenario lists it (`"assignments": ["alderwatch"]`), when a `--link PREFIX=ID` matches the start of its name
(for the existing library, whose scenario files are not edited because their hashes are cited in evidence), or
when the name starts with the assignment id. Unlinked records are listed too.

The index is evidence, not a verdict: no assignment is marked complete here. Diagnostic and replayed evidence are
labelled as such; only a natural start with live or replayed ordinary inputs counts toward natural acceptance,
and a person still decides acceptance against the assignment's own gate.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def start_kind(rep):
    mode = (rep.get('start') or {}).get('mode')
    if mode == 'natural':
        return 'natural'
    if mode == 'existing-save':
        return 'existing-save'
    return 'diagnostic' if mode == 'diagnostic' else (mode or 'unknown')


def run_record(path, root):
    rep = json.loads(path.read_text())
    folder = path.parent
    replay = 'replay' in rep
    rec = dict(kind='run', report=str(path.relative_to(root)), scenario=rep.get('scenario'), scenario_file=rep.get('scenario_file'),
               status=rep.get('status') or ('passed' if rep.get('ok') else 'failed'), start=start_kind(rep),
               inputs='replayed route' if replay else 'live', rom_sha256=rep.get('rom_sha256'),
               elf_sha256=rep.get('elf_sha256'), scenario_sha256=rep.get('scenario_sha256'),
               route=(rep.get('route') or {}).get('sha256'), replay_rom_changed=(rep.get('replay') or {}).get('rom_changed', False),
               steps=len(rep.get('steps') or []), error=rep.get('error'), failure_kind=rep.get('failure_kind'),
               screenshots=sorted(str(p.relative_to(root)) for p in folder.glob('*.png'))[:40],
               native_saves=sorted(str(p.relative_to(root)) for p in folder.glob('native-save-*.sav')))
    rec['natural_evidence'] = rec['status'] == 'passed' and rec['start'] in ('natural', 'existing-save') and 'DIAGNOSTIC' not in str(
        (rep.get('evidence') or {}).get('start', ''))
    return rec


def chain_record(path, root):
    rep = json.loads(path.read_text())
    return dict(kind='chain', report=str(path.relative_to(root)), scenario=rep.get('name'), status=rep.get('status'),
                start='natural', inputs='live', rom_sha256=rep.get('rom_sha256'), elf_sha256=rep.get('elf_sha256'),
                segments=[dict(scenario=s.get('scenario'), status=s.get('status'), checkpoint=s.get('checkpoint')) for s in rep.get('segments', [])],
                resumed_from=rep.get('resumed_from'), error=rep.get('error'),
                natural_evidence=rep.get('status') == 'passed')


def tracker_ids(tracker):
    d = json.loads(Path(tracker).read_text())
    return [e['id'] for e in d['entries']]


def link(rec, scenario_json, ids, links=()):
    named = (scenario_json or {}).get('assignments')
    if named:
        return [a for a in named if a in ids] or None
    name = (rec.get('scenario') or '').lower()
    hit = sorted({i for pre, i in links if name.startswith(pre.lower()) and i in ids})
    if hit:
        return hit
    hit = [i for i in ids if name.startswith(i.lower() + '-') or name == i.lower()]
    return hit or None


def build(runs, tracker, links=()):
    runs = Path(runs)
    ids = tracker_ids(tracker)
    records = []
    chain_dirs = {p.parent for p in runs.rglob('chain-report.json')}
    for p in sorted(runs.rglob('chain-report.json')):
        records.append(chain_record(p, runs))
    for p in sorted(runs.rglob('report.json')):
        if p.parent.parent in chain_dirs:
            continue                                     # a chain segment: its chain record holds it
        try:
            records.append(run_record(p, runs))
        except (ValueError, OSError) as e:
            records.append(dict(kind='run', report=str(p.relative_to(runs)), status='unreadable', error=str(e), natural_evidence=False))
    for r in records:
        sc = None
        scenario_file = r.get('scenario_file')
        if scenario_file and Path(scenario_file).is_file():
            sc = json.loads(Path(scenario_file).read_text())
        r['assignments'] = link(r, sc, ids, links)
    by = {}
    for r in records:
        for a in r['assignments'] or ['(unlinked)']:
            by.setdefault(a, []).append(r)
    index = dict(version=1, tracker=str(tracker), tracker_sha256=hashlib.sha256(Path(tracker).read_bytes()).hexdigest(),
                 note='evidence, not acceptance: no assignment is closed by this index', records=records,
                 by_assignment={a: [x['report'] for x in v] for a, v in sorted(by.items())})
    md = ['# Evidence index', '', 'Evidence, not acceptance: no assignment is closed here.', '',
          '| assignment | report | kind | start | inputs | status | natural |', '|---|---|---|---|---|---|---|']
    for a, v in sorted(by.items()):
        for r in v:
            md.append(f"| {a} | {r['report']} | {r['kind']} | {r.get('start')} | {r.get('inputs')} | {r['status']} | "
                      f"{'yes' if r.get('natural_evidence') else 'no'} |")
    return index, '\n'.join(md) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('runs'); ap.add_argument('--tracker', default=str(ROOT / 'docs/ashfall-master-tracker.json'))
    ap.add_argument('--out'); ap.add_argument('--link', action='append', default=[], metavar='PREFIX=ID',
                                               help='scenario or chain names starting with PREFIX belong to assignment ID')
    a = ap.parse_args(argv)
    index, md = build(a.runs, a.tracker, [tuple(x.split('=', 1)) for x in a.link])
    out = Path(a.out or a.runs); out.mkdir(parents=True, exist_ok=True)
    (out / 'evidence-index.json').write_text(json.dumps(index, indent=1))
    (out / 'evidence-index.md').write_text(md)
    n = len(index['records']); ok = sum(r['status'] == 'passed' for r in index['records'])
    print(f'{n} reports indexed ({ok} passed, {n - ok} not), {len(index["by_assignment"])} assignment groups')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
