#!/usr/bin/env python3
"""One result summary for native gameplay evidence: collected is not passed.

    python3 evidence_summary.py EVIDENCE_DIR [--title T]

Reads every field battle report (field-*/report.json, field_battle.py), every
battle motion verdict (verdict.md, battle_motion_verdict.py) and every capture
exit line (summary.txt: '<label> ... exit N'), and writes
EVIDENCE_DIR/results.json (machine-readable) and EVIDENCE_DIR/results.md
(human-readable, also appended to $GITHUB_STEP_SUMMARY when set). Exits 1 when
any required test failed or nothing was found, so a workflow that collected
evidence still turns red when the gameplay it recorded did not pass.
"""
import argparse, json, os, re, sys
from pathlib import Path


def field_results(root):
    out = []
    for p in sorted(root.glob('field-*/report.json')):
        r = json.loads(p.read_text())
        exp, aft = r.get('expect') or {}, r.get('after') or {}
        failed = [k for k, ok in (r.get('checks') or {}).items() if not ok]
        why = []
        if r.get('error'):
            why.append(r['error'])
        for k in failed:
            if k == 'flags':
                bad = {f: (v, aft.get('flags', {}).get(hex(int(f)))) for f, v in exp.get('flags', {}).items()
                       if aft.get('flags', {}).get(hex(int(f))) != v}
                why.append('flags expected/actual ' + ', '.join(f'{hex(int(f))} {e}/{a}' for f, (e, a) in bad.items()))
            elif k == 'scene':
                why.append(f"scene {aft.get('scene')} (expected {exp.get('scene')})")
            else:
                why.append(f"{k} {aft.get(k)} (expected {exp.get(k)})")
        if failed and aft.get('sequence_result') == -1:
            why.append('the party was defeated')
        out.append(dict(kind='field battle', name=r.get('case') or p.parent.name[6:], passed=bool(r.get('passed')),
                        why='; '.join(why), report=str(p.relative_to(root))))
    return out


def motion_results(root):
    out = []
    for p in sorted(root.rglob('verdict.md')):
        text = p.read_text()
        m = re.search(r'\*\*(PASS|FAIL)\*\*: (\d+) of (\d+)', text)
        fails = [l.split('|')[1].strip() for l in text.splitlines() if l.startswith('|') and '| FAIL |' in l]
        out.append(dict(kind='battle motion', name=str(p.parent.relative_to(root)) or 'verdict',
                        passed=bool(m and m.group(1) == 'PASS'),
                        why=(f'{m.group(2)} of {m.group(3)} checks passed; failed: ' + ', '.join(fails)) if m and fails else '',
                        report=str(p.relative_to(root))))
    return out


def capture_results(root):
    out = []
    for p in sorted(root.rglob('summary.txt')):
        for line in p.read_text().splitlines():
            m = re.match(r'(\S+) (?:capture |build )?(?:exit|failed)\s*(\d*)', line)
            if m and not line.startswith('verdict'):
                code = int(m.group(2) or 1)
                out.append(dict(kind='capture run', name=m.group(1), passed=code == 0,
                                why='' if code == 0 else line, report=str(p.relative_to(root))))
    return out


def scenario_results(root):
    """Existing ashfall_runner reports, not a new playthrough or a promotion gate."""
    out = []
    for p in sorted(root.rglob('report.json')):
        r = json.loads(p.read_text())
        if 'scenario' not in r or 'steps' not in r:
            continue
        passed = r.get('ok') is True and r.get('status') == 'passed' and not r.get('error')
        out.append(dict(kind='native scenario', name=r['scenario'], passed=passed,
                        why='' if passed else str(r.get('error') or r.get('status') or 'incomplete'),
                        rom_sha256=r.get('rom_sha256'), report=str(p.relative_to(root))))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', type=Path); ap.add_argument('--title', default='Native gameplay results')
    a = ap.parse_args()
    results = field_results(a.root) + motion_results(a.root) + capture_results(a.root) + scenario_results(a.root)
    passed = sum(r['passed'] for r in results)
    ok = bool(results) and passed == len(results)
    src = (a.root / 'source.txt').read_text().strip() if (a.root / 'source.txt').exists() else ''
    roms = [l for f in ('rom.sha256', 'release.sha256', 'diag.sha256') if (a.root / f).exists()
            for l in (a.root / f).read_text().splitlines()]
    (a.root / 'results.json').write_text(json.dumps(dict(
        verdict='PASS' if ok else 'FAIL', passed=passed, total=len(results), source=src, roms=roms,
        results=results), indent=1) + '\n')
    md = [f'## {a.title}: {"PASS" if ok else "FAIL"} ({passed} of {len(results)})', '',
          'Evidence collection and gameplay verification are separate: this verdict is the gameplay result.', '',
          f'- source: {src or "not recorded"}', *[f'- rom: `{r}`' for r in roms], '',
          '| test | kind | result | why |', '|---|---|---|---|']
    md += [f"| {r['name']} | {r['kind']} | {'pass' if r['passed'] else '**FAIL**'} | {r['why']} |" for r in results]
    if not results:
        md.append('| (none) | | **FAIL** | no reports found |')
    text = '\n'.join(md) + '\n'
    (a.root / 'results.md').write_text(text)
    print(text)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as f:
            f.write(text)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
