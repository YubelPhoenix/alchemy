#!/usr/bin/env python3
"""Validate permanent coverage and list overdue or unconfirmed work. Never upgrades acceptance.

    master_tracker.py [--against REV] [--release] [--github]
    master_tracker.py checkpoint [--against REV] [--evidence DIR ...] [--out DIR]

ERROR lines are release-blocking (a broken tracker, a lost assignment or
requirement, an acceptance that is not supported or that regressed); WARN
lines are work-in-progress signals that never fail a development build.
--release turns every open assignment into an error. --against compares
with the tracker, worklist and continuity review at a git revision (the
previous checkpoint; default the last earlier commit that changed the tracker).
"""
import argparse
import json
import sys
import re
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
REQUIRED = set('alderwatch blackmere waystation mournhollow parish veilrest survey gaol ossuary aqueduct observatory hollow-roots forbidden-sanctum aja ash-jenna kegare sarah heart mystery vale sol vault goma bilibin tret mercury mogall fuchin altin lamakan kalay tolbi altmiller babi gondowan lalivero venus ending formations gear abilities architecture music sprites dialogue native integration continuity tracker rift wraith side-areas map-editor legacy-audit release'.split())
LEVELS = {'unverified','source','host','build','diagnostic','natural'}
LOCATION_GATE = {'architecture','visual_presentation','gameplay','narrative','native_verification'}

def audit(data):
    errors, warnings = [], []
    rows = data['entries']; current = data['checkpoint']
    ids = [row['id'] for row in rows]
    if len(ids) != len(set(ids)): errors.append('Duplicate tracker IDs')
    if REQUIRED-set(ids): errors.append('Missing required work: '+', '.join(sorted(REQUIRED-set(ids))))
    if sum(data['policy']['allocation'].values()) != 100: errors.append('Allocation does not total 100%')
    for row in rows:
        ident = row['id']; last = row['last_known_pass']
        if row['evidence_level'] not in LEVELS: errors.append(f'{ident}: invalid evidence level')
        if not row['known'].strip() or not row['next'].strip(): errors.append(f'{ident}: missing evidence or next action')
        if row['status'] not in {'open','accepted'}: errors.append(f'{ident}: invalid status')
        if row['status']=='accepted' and (row['evidence_level']!='natural' or not row.get('acceptance_evidence')): errors.append(f'{ident}: unsupported acceptance')
        if row['group'] in {'Settlements','Dungeons'}:
            gate=row.get('quality_gate',{})
            if set(gate)!=LOCATION_GATE: errors.append(f'{ident}: missing location quality criteria')
            for criterion,item in gate.items():
                if item.get('status') not in {'review_required','failed','accepted'} or not item.get('evidence','').strip(): errors.append(f'{ident}: unsupported {criterion} quality state')
            if row['status']=='accepted' and any(item.get('status')!='accepted' for item in gate.values()): errors.append(f'{ident}: location quality acceptance incomplete')
        if last is not None and (not isinstance(last,int) or last>current or last<1): errors.append(f'{ident}: invalid pass')
        elif row['status']=='open':
            if last is None: warnings.append(f'{ident}: last substantive pass unknown; inspect history')
            elif current-last>=data['policy']['stale_after_passes']: warnings.append(f'{ident}: {current-last} passes since last known work')
    return errors,warnings

# The six permanent workstreams, from each row's group (a row may name its own).
GROUP_WORKSTREAM = {
    'Mandatory campaign': 'mandatory_campaign', 'Settlements': 'original_world_expansion',
    'Dungeons': 'original_world_expansion', 'Presentation': 'existing_content_completion',
    'Characters': 'original_character_development', 'Combat and progression': 'combat_equipment_progression',
    'Engineering and QA': 'engineering_qa'}
LEVEL_RANK = ['unverified', 'source', 'host', 'build', 'diagnostic', 'natural']
DOCS = ('docs/', 'README', 'CHANGELOG')
WORKLIST = 'docs/ashfall-historical-technical-worklist.md'
CONTINUITY = 'docs/ashfall-continuity-review.md'
OUTSTANDING = re.compile(r'(remains? (outstanding|open|pending)|untested|not (yet )?(tested|accepted|reviewed)|pending)', re.I)


def workstream(row):
    return row.get('workstream') or GROUP_WORKSTREAM.get(row['group'])


def git(*args):
    r = subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def at(rev, path):
    return git('show', f'{rev}:{path}')


def worklist_items(text):
    return [l.strip() for l in (text or '').splitlines() if re.match(r'\s*\d+\.\s', l)]


def outstanding_reviews(text):
    return [l.strip('- ').strip() for l in (text or '').splitlines() if l.startswith('- ') and OUTSTANDING.search(l)]


def rotation_audit(data):
    """Allocation and repetition across the pass log, when the tracker keeps one:
    passes: [{"pass": 371, "entries": ["aqueduct"], "substantive": true}, ...]."""
    warnings, policy = [], data['policy']
    by_id = {r['id']: r for r in data['entries']}
    unknown = sorted({w for r in data['entries'] for w in [workstream(r)] if w not in policy['allocation']})
    errors = [f'workstream not in the allocation: {", ".join(map(str, unknown))}'] if unknown else []
    log = [p for p in data.get('passes', []) if p.get('substantive', True)]
    streams = [Counter(workstream(by_id[i]) for i in p['entries'] if i in by_id).most_common(1)[0][0]
               for p in log if any(i in by_id for i in p['entries'])]
    limit = policy.get('max_consecutive_passes', 3)
    run = 1
    for a, b in zip(streams, streams[1:]):
        run = run + 1 if a == b else 1
    if streams and run > limit:
        warnings.append(f'{run} consecutive passes on {streams[-1]} (limit {limit})')
    window = streams[-policy.get('allocation_window', 12):]
    if len(window) >= 6:
        share = Counter(window)
        for w, target in policy['allocation'].items():
            actual = round(100 * share[w] / len(window))
            if abs(actual - target) > policy.get('allocation_tolerance', 15):
                warnings.append(f'allocation: {w} {actual}% of the last {len(window)} passes (target {target}%)')
    return errors, warnings


def history_audit(data, rev):
    """Compare with the checkpoint at rev: nothing may vanish or regress silently."""
    errors, warnings = [], []
    old_text = at(rev, 'docs/ashfall-master-tracker.json')
    if old_text is None:
        return errors, [f'no tracker at {rev}; history checks skipped']
    old = {r['id']: r for r in json.loads(old_text)['entries']}
    new = {r['id']: r for r in data['entries']}
    for ident in sorted(set(old) - set(new)):
        errors.append(f'{ident}: assignment disappeared since {rev}')
    changed = (git('diff', '--name-only', rev, 'HEAD') or '').split()
    docs_only = bool(changed) and all(f.startswith(DOCS) or f.endswith('.md') for f in changed)
    for ident, row in new.items():
        was = old.get(ident)
        if not was:
            continue
        if was['status'] == 'accepted' and row['status'] != 'accepted' and not row.get('reopened'):
            errors.append(f'{ident}: accepted content regressed to {row["status"]} with no "reopened" reason')
        for gate, item in was.get('quality_gate', {}).items():
            if item.get('status') == 'accepted' and row.get('quality_gate', {}).get(gate, {}).get('status') != 'accepted' \
                    and not row.get('reopened'):
                errors.append(f'{ident}: {gate} acceptance withdrawn with no "reopened" reason')
        a, b = was.get('last_known_pass'), row.get('last_known_pass')
        if isinstance(a, int) and isinstance(b, int) and b < a:
            errors.append(f'{ident}: last substantive pass went back from {a} to {b}')
        if isinstance(b, int) and b != a and docs_only:
            warnings.append(f'{ident}: last substantive pass moved to {b}, but only documentation changed since {rev}')
        if LEVEL_RANK.index(row['evidence_level']) < LEVEL_RANK.index(was['evidence_level']) and not row.get('reopened'):
            warnings.append(f'{ident}: evidence fell from {was["evidence_level"]} to {row["evidence_level"]}')
    lost = [i for i in worklist_items(at(rev, WORKLIST)) if i not in worklist_items((ROOT / WORKLIST).read_text()
                                                                                    if (ROOT / WORKLIST).exists() else '')]
    for item in lost:
        errors.append(f'historical requirement removed or reworded without reconciliation: {item[:90]}')
    return errors, warnings


def evidence_audit(data, release):
    errors, warnings = [], []
    for row in data['entries']:
        gate = row.get('quality_gate', {})
        if gate.get('native_verification', {}).get('status') == 'accepted' and row['evidence_level'] != 'natural':
            errors.append(f'{row["id"]}: native verification accepted without natural evidence')
        if row['status'] == 'open' and row['group'] in {'Settlements', 'Dungeons', 'Mandatory campaign'} \
                and LEVEL_RANK.index(row['evidence_level']) < LEVEL_RANK.index('diagnostic'):
            warnings.append(f'{row["id"]}: no native gameplay evidence yet ({row["evidence_level"]})')
        if release and row['status'] != 'accepted':
            errors.append(f'{row["id"]}: open at release')
    text = (ROOT / CONTINUITY).read_text() if (ROOT / CONTINUITY).exists() else ''
    for item in outstanding_reviews(text):
        warnings.append(f'continuity review outstanding: {item[:100]}')
    return errors, warnings


def default_rev():
    """The previous checkpoint: the last commit before HEAD that changed the tracker."""
    revs = (git('log', '--format=%H', '-n', '2', 'HEAD', '--', 'docs/ashfall-master-tracker.json') or '').split()
    if len(revs) == 2 and revs[0] == (git('rev-parse', 'HEAD') or '').strip():
        return revs[1]
    return revs[0] if revs else ((git('merge-base', 'HEAD', 'origin/main') or '').strip() or None)


def manifest_audit(data):
    """Location manifests (location_manifest.py): broken or missing manifests and
    acceptance with open items are errors; open items are one summary warning."""
    import location_manifest
    errors, open_items = location_manifest.audit(data)
    return errors, ([f'{len(open_items)} open location manifest items (python3 tools/qa/location_manifest.py check '
                      f'--show-open); they block acceptance only'] if open_items else [])


def full_audit(data, rev=None, release=False):
    errors, warnings = audit(data)
    e, w = manifest_audit(data); errors += e; warnings += w
    for e, w in (rotation_audit(data), evidence_audit(data, release), history_audit(data, rev) if rev else ([], [])):
        errors += e; warnings += w
    return errors, warnings


def checkpoint(data, rev, evidence_dirs, out):
    """Write checkpoint.json and CHECKPOINT.md: what a new session must know."""
    errors, warnings = full_audit(data, rev)
    head = (git('rev-parse', 'HEAD') or '').strip(); tree = (git('rev-parse', 'HEAD^{tree}') or '').strip()
    rows = data['entries']; cur = data['checkpoint']
    open_rows = [r for r in rows if r['status'] != 'accepted']
    alloc = Counter(workstream(r) for r in open_rows)
    tests = []
    for d in evidence_dirs:
        for f in sorted(Path(d).rglob('summary.txt')) + sorted(Path(d).rglob('verdict.md')):
            tests.append(dict(file=str(f), failed=[l for l in f.read_text().splitlines()
                                                    if re.search(r'exit [1-9]|\bFAIL\b|failed', l)]))
    blockers = [dict(id=r['id'], gate=g, evidence=i['evidence']) for r in rows
                for g, i in r.get('quality_gate', {}).items() if i.get('status') == 'failed']
    stale = sorted(open_rows, key=lambda r: (r['last_known_pass'] is not None, r['last_known_pass'] or 0))
    deficit = sorted(data['policy']['allocation'], key=lambda w: -data['policy']['allocation'][w])
    record = dict(
        commit=head, tree=tree, pass_=cur, compared_with=rev,
        audit=dict(errors=errors, warnings=warnings),
        outstanding=[dict(id=r['id'], workstream=workstream(r), last_substantive_pass=r['last_known_pass'],
                          evidence=r['evidence_level'], known=r['known'], next=r['next']) for r in open_rows],
        allocation=dict(target=data['policy']['allocation'], open_by_workstream=dict(alloc)),
        verified=[dict(id=r['id'], evidence=r['evidence_level'], known=r['known'])
                  for r in rows if r['evidence_level'] in ('diagnostic', 'natural')],
        tests=tests, blockers=blockers,
        next_actions=[dict(id=r['id'], workstream=workstream(r), next=r['next']) for r in stale[:8]],
        requirements=dict(historical=WORKLIST, historical_items=len(worklist_items(
            (ROOT / WORKLIST).read_text() if (ROOT / WORKLIST).exists() else '')),
            policy='docs/ashfall-tracker-policy.md', canon='docs/ashfall-current-canon.md', continuity=CONTINUITY),
        evidence_branches=sorted(l.split('refs/heads/')[-1] for l in (git('ls-remote', '--heads', 'origin', 'evidence/*') or '').splitlines()))
    record['pass'] = record.pop('pass_')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'checkpoint.json').write_text(json.dumps(record, indent=1) + '\n')
    md = [f'# Ashfall checkpoint, pass {cur}', '', f'- commit `{head}`, tree `{tree}`, compared with `{rev}`',
          f'- tracker: {len(rows)} assignments, {len(open_rows)} open; {len(errors)} errors, {len(warnings)} warnings', '',
          '## Release-blocking errors', *([f'- {e}' for e in errors] or ['- none']), '',
          '## Open assignments by workstream (target share)']
    for w, t in data['policy']['allocation'].items():
        md.append(f'- {w} ({t}%): {", ".join(r["id"] for r in open_rows if workstream(r) == w)}')
    md += ['', '## Next actions (least recently worked first)', *[f'- **{a["id"]}** ({a["workstream"]}): {a["next"]}'
                                                                  for a in record['next_actions']],
           '', '## Failed tests in the evidence given', *([f'- {t["file"]}: {"; ".join(t["failed"])}' for t in tests if t['failed']]
                                                           or ['- none given or none failed']),
           '', '## Blockers (failed quality gates)', *([f'- {b["id"]} {b["gate"]}: {b["evidence"]}' for b in blockers] or ['- none recorded']),
           '', '## Warnings', *[f'- {w}' for w in warnings],
           '', '## Permanent and historical requirements',
           f'- {WORKLIST} ({record["requirements"]["historical_items"]} items), docs/ashfall-tracker-policy.md, '
           f'docs/ashfall-current-canon.md, {CONTINUITY}',
           '', '## Evidence branches', *[f'- {b}' for b in record['evidence_branches']]]
    (out / 'CHECKPOINT.md').write_text('\n'.join(md) + '\n')
    return errors


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('command', nargs='?', default='audit', choices=['audit', 'checkpoint'])
    p.add_argument('--path', type=Path, default=ROOT / 'docs/ashfall-master-tracker.json')
    p.add_argument('--against', default=None, help='git revision of the previous checkpoint')
    p.add_argument('--release', action='store_true')
    p.add_argument('--github', action='store_true', help='print GitHub annotations')
    p.add_argument('--evidence', nargs='*', default=[])
    p.add_argument('--out', type=Path, default=Path('checkpoint'))
    args = p.parse_args(argv)
    data = json.loads(args.path.read_text())
    rev = args.against or default_rev()
    if args.command == 'checkpoint':
        errors = checkpoint(data, rev, args.evidence, args.out)
        print(f'wrote {args.out}/CHECKPOINT.md and checkpoint.json; {len(errors)} errors')
        return bool(errors)
    errors, warnings = full_audit(data, rev, args.release)
    print(f"Pass {data['checkpoint']}: {len(data['entries'])} tracked assignments; {len(warnings)} warnings; "
          f"{len(errors)} release-blocking errors (compared with {rev})")
    for item in warnings: print(('::warning::' if args.github else 'WARN: ') + item)
    for item in errors: print(('::error::' if args.github else 'ERROR: ') + item)
    return bool(errors)


if __name__ == '__main__': raise SystemExit(main())
