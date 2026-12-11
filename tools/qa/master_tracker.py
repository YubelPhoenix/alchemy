#!/usr/bin/env python3
"""Validate permanent coverage and list overdue or unconfirmed work. Never upgrades acceptance.

    master_tracker.py [--against REV] [--release] [--github]
    master_tracker.py checkpoint [--against REV] [--evidence DIR ...] [--out DIR] [--require-clean]
    master_tracker.py roadmap [--evidence DIR ...] [--limit N]

ERROR lines are release-blocking (a broken tracker, a lost assignment or
requirement, an acceptance that is not supported or that regressed); WARN
lines are work-in-progress signals that never fail a development build.
--release turns every open assignment into an error. --against compares
with the tracker, worklist and continuity review at a git revision (the
previous checkpoint; default the last earlier commit that changed the tracker).

Neglect detection (Pass 456 audit). One date cannot say three things, so each row's
`audit` block keeps them apart: last_implementation_pass (source or content changed
for this assignment), last_evidence_pass (latest native or host test of it, reruns
included) and last_text_pass (dialogue-only revisions). Staleness is judged on the
implementation date; a row worked only by retests or text edits is reported as such.
The pass log is reconciled against the rows: missing pass numbers, a logged
substantive pass newer than the row's date, and rows that never appear in the log
are all warned, unless the row's audit records why. Native runner failures (report.json
ok/status/error and the runner's exit code, read by native_results.py) are attributed
to rows and must stay listed in audit.open_native_failures until a passing rerun on a
later build is recorded; an empty "failed tests" section never means "no failures"
unless native evidence was actually given.
"""
import argparse
import tracker_schema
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

def active_pass(data):
    """An explicitly open next pass may contain dated work, not a closed checkpoint."""
    current = data['checkpoint']
    pending = data.get('open_pass')
    if type(pending) is not int or pending != current + 1:
        return current
    working = data.get('working_pass', pending)
    return working if type(working) is int and working >= pending else pending


def audit(data):
    errors, warnings = [], []
    rows = data['entries']; current = active_pass(data)
    if 'open_pass' in data:
        if type(data['open_pass']) is not int or data['open_pass'] != data['checkpoint'] + 1:
            errors.append('open_pass must be exactly the next pass after the official checkpoint')
        else:
            warnings.append(f'Pass {data["open_pass"]} remains open; official checkpoint {data["checkpoint"]} unchanged')
    if 'working_pass' in data:
        working = data['working_pass']
        if 'open_pass' not in data or type(working) is not int or working < data['checkpoint'] + 1:
            errors.append('working_pass requires an open pass and cannot predate it')
        elif current != working:
            errors.append('working_pass requires a valid open pass')
        elif working != data['open_pass']:
            warnings.append(f'Working pass {working} records later development without closing the official open pass')
    ids = [row['id'] for row in rows]
    if len(ids) != len(set(ids)): errors.append('Duplicate tracker IDs')
    if REQUIRED-set(ids): errors.append('Missing required work: '+', '.join(sorted(REQUIRED-set(ids))))
    if sum(data['policy']['allocation'].values()) != 100: errors.append('Allocation does not total 100%')
    for row in rows:
        ident = row['id']; last = row['last_known_pass']
        if row['evidence_level'] not in LEVELS: errors.append(f'{ident}: invalid evidence level')
        conv = tracker_schema.converted(row)  # schema 2 entries: status and next live in development/release/requirements
        if not row['known'].strip() or (not conv and not row['next'].strip()): errors.append(f'{ident}: missing evidence or next action')
        if not conv and row['status'] not in {'open','accepted'}: errors.append(f'{ident}: invalid status')
        if row.get('status')=='accepted' and (row['evidence_level']!='natural' or not row.get('acceptance_evidence')): errors.append(f'{ident}: unsupported acceptance')
        if row['group'] in {'Settlements','Dungeons'}:
            gate=row.get('quality_gate',{})
            if set(gate)!=LOCATION_GATE: errors.append(f'{ident}: missing location quality criteria')
            for criterion,item in gate.items():
                if item.get('status') not in {'review_required','failed','accepted'} or not item.get('evidence','').strip(): errors.append(f'{ident}: unsupported {criterion} quality state')
            if row.get('status')=='accepted' and any(item.get('status')!='accepted' for item in gate.values()): errors.append(f'{ident}: location quality acceptance incomplete')
        if last is not None and (not isinstance(last,int) or last>current or last<1): errors.append(f'{ident}: invalid pass')
        elif row.get('status','open')=='open' and not (conv and row['development'].get('state') != 'active'):
            if last is None: warnings.append(f'{ident}: last substantive pass unknown; inspect history')
            elif current-last>=data['policy']['stale_after_passes']: warnings.append(f'{ident}: {current-last} passes since last known work')
    return errors,warnings

CLASSES = {'complete', 'experimentally_verified', 'partial', 'implemented_unverified', 'not_started',
           'requires_historical_reconciliation'}
SUPPLEMENTARY = 'Maritime (supplementary)'
# Run names that do not contain their row id.
RUN_ALIASES = {'nyunpa': 'fuchin', 'kolima': 'tret', 'crossbone': 'rift', 'harmel': 'rift', 'umbral': 'rift',
               'maze': 'rift', 'tolbi-docks': 'tolbi', 'veylan': 'maritime-e3', 'xian': 'kegare', 'suhalla': 'gondowan'}


def run_owner(name, ids):
    """The tracker row a native run belongs to, from its name; None when unclear."""
    base = name.split('/')[-1].lower()
    base = re.sub(r'^(revised|final|retry|v\d+)-', '', base)
    hits = [i for i in sorted(ids, key=len, reverse=True) if re.search(rf'(^|-){re.escape(i)}(-|$)', base)]
    if hits:
        return hits[0]
    for alias, ident in RUN_ALIASES.items():
        if alias in base and ident in ids:
            return ident
    return None


def neglect_audit(data):
    """Audit blocks, date reconciliation against the pass log, and unresolved native failures."""
    errors, warnings = [], []
    cur = active_pass(data)
    log = data.get('passes', [])
    logged = {p['pass'] for p in log}
    reconciled = {g['pass'] for g in data.get('pass_log_gaps', [])}
    if log:
        missing = [n for n in range(min(logged), data['checkpoint'] + 1) if n not in logged and n not in reconciled]
        if missing:
            warnings.append(f'pass log has no record for passes {compress(missing)}; record them or explain in pass_log_gaps')
    last_logged = {}
    for p in log:
        if p.get('substantive', True):
            for i in p['entries']:
                last_logged[i] = max(last_logged.get(i, 0), p['pass'])
    for row in data['entries']:
        ident, a = row['id'], row.get('audit')
        if row['group'] == SUPPLEMENTARY and not row.get('workstream'):
            errors.append(f'{ident}: supplementary row needs a workstream')
        if not a:
            warnings.append(f'{ident}: no audit block (classification and separate dates); see docs/ashfall-tracker-policy.md')
            continue
        if a.get('classification') not in CLASSES:
            errors.append(f'{ident}: audit classification must be one of {sorted(CLASSES)}')
        if a.get('classification') == 'complete' and row['status'] != 'accepted':
            errors.append(f'{ident}: audit says complete but the row is not accepted with natural evidence')
        for key in ('last_implementation_pass', 'last_evidence_pass', 'last_text_pass'):
            v = a.get(key)
            if v is not None and (type(v) is not int or v < 1 or v > cur):
                errors.append(f'{ident}: audit {key} invalid')
        impl, known = a.get('last_implementation_pass'), row['last_known_pass']
        if impl != known and not a.get('date_finding'):
            warnings.append(f'{ident}: last_known_pass {known} disagrees with audited implementation pass {impl}')
        # audit() already warns on last_known_pass; add only what the separate dates change.
        if row['status'] == 'open' and impl != known:
            if impl is None:
                warnings.append(f'{ident}: no implementation pass established; historical reconciliation required')
            elif cur - impl >= data['policy']['stale_after_passes']:
                ev = a.get('last_evidence_pass')
                extra = f'; only tests since (last evidence pass {ev})' if ev and ev > impl else ''
                warnings.append(f'{ident}: {cur - impl} passes since last implementation (tracker date {known}){extra}')
        lg = last_logged.get(ident)
        if lg and isinstance(impl, int) and lg > impl and not a.get('date_finding'):
            warnings.append(f'{ident}: pass log records substantive work in {lg}, after the audited implementation pass {impl}')
        if row['status'] == 'open' and ident not in last_logged and not a.get('date_finding'):
            warnings.append(f'{ident}: never appears as substantive work in the pass log')
        for f in a.get('open_native_failures', []):
            if not isinstance(f, dict):
                errors.append(f'{ident}: audit.open_native_failures holds plain text, not a record with run/error: {str(f)[:60]}')
                continue
            warnings.append(f'{ident}: unresolved native failure from pass {f.get("pass")}: {f.get("run")}: {f.get("error", "")[:90]}')
    return errors, warnings


def compress(nums):
    out, start = [], None
    for n in sorted(nums) + [None]:
        if start is None:
            start = prev = n
        elif n is not None and n == prev + 1:
            prev = n
        else:
            out.append(str(start) if start == prev else f'{start}-{prev}')
            start = prev = n
    return ', '.join(out)


def native_attribution(data, evidence_dirs):
    """Native runs from the evidence given, attributed to rows: (runs, by_row, unattributed)."""
    import native_results
    runs, legacy = native_results.collect(evidence_dirs) if evidence_dirs else ({}, [])
    ids = {r['id'] for r in data['entries']}
    by_row, unattributed = {}, []
    for name, run in sorted(runs.items()):
        owner = run_owner(name, ids)
        (by_row.setdefault(owner, []) if owner else unattributed).append(run)
    return runs, legacy, by_row, unattributed


SEVERITY = {'failed_gate': 40, 'native_failure': 30, 'no_implementation': 25, 'mandatory': 15, 'no_native': 10}


def roadmap(data, evidence_dirs=()):
    """Open rows ranked by severity, then dependencies (rows other rows wait on first), then age."""
    cur = data['checkpoint']
    _, _, by_row, _ = native_attribution(data, list(evidence_dirs))
    blocks = Counter(d for r in data['entries'] for d in r.get('audit', {}).get('blocked_by', []))
    ranked = []
    for row in data['entries']:
        if row['status'] == 'accepted':
            continue
        a = row.get('audit', {})
        impl = a.get('last_implementation_pass')
        reasons, score = [], 0
        if any(i.get('status') == 'failed' for i in row.get('quality_gate', {}).values()):
            score += SEVERITY['failed_gate']; reasons.append('failed quality gate')
        fails = a.get('open_native_failures', []) + [dict(run=r['name']) for r in by_row.get(row['id'], []) if r['outcome'] == 'failed']
        if fails:
            score += SEVERITY['native_failure']; reasons.append(f'{len(fails)} native failure(s)')
        if impl is None:
            score += SEVERITY['no_implementation']; reasons.append('no established implementation pass')
        if workstream(row) == 'mandatory_campaign':
            score += SEVERITY['mandatory']; reasons.append('mandatory campaign')
        if LEVEL_RANK.index(row['evidence_level']) < LEVEL_RANK.index('diagnostic'):
            score += SEVERITY['no_native']; reasons.append(f'evidence only {row["evidence_level"]}')
        if blocks[row['id']]:
            score += 5 * blocks[row['id']]; reasons.append(f'blocks {blocks[row["id"]]} other row(s)')
        if a.get('blocked_by'):
            score -= 30; reasons.append('waits on ' + ', '.join(a['blocked_by']))
        age = cur - impl if isinstance(impl, int) else cur - 359
        score += min(age, 100) // 5
        reasons.append(f'{age} passes since implementation' if isinstance(impl, int) else 'age unknown')
        ranked.append(dict(id=row['id'], workstream=workstream(row), score=score, reasons=reasons,
                           blocked_by=a.get('blocked_by', []), next=a.get('next_step') or row['next']))
    ranked.sort(key=lambda r: (-r['score'], r['id']))
    return ranked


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
        if was.get('status') == 'accepted' and row.get('status', 'accepted') != 'accepted' and not row.get('reopened'):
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
    if release and "open_pass" in data:
        errors.append("Cannot release with an open development pass")
    for row in data['entries']:
        gate = row.get('quality_gate', {})
        if gate.get('native_verification', {}).get('status') == 'accepted' and row['evidence_level'] != 'natural':
            errors.append(f'{row["id"]}: native verification accepted without natural evidence')
        if row['status'] == 'open' and row['group'] in {'Settlements', 'Dungeons', 'Mandatory campaign', SUPPLEMENTARY} \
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


def finite_acceptance_audit(data):
    """Frozen acceptance lists are mandatory for their assigned rows."""
    errors = []
    for row in data['entries']:
        ref = row.get('acceptance_checklist')
        if not ref:
            continue
        try:
            path, ident = ref.split('#', 1)
            if ident != row['id'] or path != 'docs/acceptance/first-ten.json':
                raise ValueError('checklist reference mismatch')
            a = json.loads((ROOT / path).read_text())['assignments'][ident]
            items = a['items']
            ids = [i['id'] for i in items]
            if not items or len(ids) != len(set(ids)):
                raise ValueError('empty or duplicate checklist items')
            if any(i['status'] not in {'passed', 'open', 'awaiting_author'} or
                   (i['status'] == 'passed' and not i['evidence']) for i in items):
                raise ValueError('invalid checklist status or missing evidence')
            remaining = [i['id'] for i in items if i['status'] != 'passed']
            expected = dict(passed=len(items)-len(remaining), total=len(items),
                            author_signoff=a['author_signoff'], remaining=remaining)
            if row.get('acceptance_progress') != expected:
                raise ValueError('tracker progress differs from frozen checklist')
            if row['status'] == 'accepted' and (remaining or not a['author_signoff']):
                raise ValueError('accepted before all checklist items and author sign-off')
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"{row['id']}: finite acceptance: {exc}")
    return errors


def full_audit(data, rev=None, release=False, strict=False):
    errors, warnings = audit(data)
    old_text = at(rev, 'docs/ashfall-master-tracker.json') if rev else None
    e, w = tracker_schema.audit(data, json.loads(old_text) if old_text else None, strict); errors += e; warnings += w
    errors += finite_acceptance_audit(data)
    e, w = manifest_audit(data); errors += e; warnings += w
    for e, w in (neglect_audit(data), rotation_audit(data), evidence_audit(data, release),
                 history_audit(data, rev) if rev else ([], [])):
        errors += e; warnings += w
    return errors, warnings


def checkpoint(data, rev, evidence_dirs, out):
    """Write checkpoint.json and CHECKPOINT.md: what a new session must know."""
    errors, warnings = full_audit(data, rev)
    head = (git('rev-parse', 'HEAD') or '').strip(); tree = (git('rev-parse', 'HEAD^{tree}') or '').strip()
    rows = data['entries']; cur = data['checkpoint']
    open_rows = [r for r in rows if r['status'] != 'accepted']
    alloc = Counter(workstream(r) for r in open_rows)
    # Native runner reports and exit codes, plus the older summary.txt/verdict.md lines.
    import native_results
    runs, legacy, by_row, unattributed = native_attribution(data, evidence_dirs)
    native = native_results.summary(runs, legacy)
    tests = legacy
    native_failed = [dict(run=n, row=run_owner(n, {r['id'] for r in rows}), detail=native_results.describe(runs[n]))
                     for n in native['failed']]
    native_incomplete = [dict(run=n, detail=native_results.describe(runs[n])) for n in native['incomplete']]
    dirty = [l for l in (git('status', '--porcelain', '--untracked-files=no') or '').splitlines() if l.strip()]
    tracker_committed = subprocess.run(['git', '-C', str(ROOT), 'diff', '--quiet', 'HEAD', '--',
                                        'docs/ashfall-master-tracker.json']).returncode == 0
    blockers = [dict(id=r['id'], gate=g, evidence=i['evidence']) for r in rows
                for g, i in r.get('quality_gate', {}).items() if i.get('status') == 'failed']
    stale = sorted(open_rows, key=lambda r: (r['last_known_pass'] is not None, r['last_known_pass'] or 0))
    deficit = sorted(data['policy']['allocation'], key=lambda w: -data['policy']['allocation'][w])
    record = dict(
        commit=head, tree=tree, pass_=cur, open_pass=data.get("open_pass"), working_pass=data.get("working_pass"), compared_with=rev,
        worktree=dict(clean=not dirty, tracker_committed=tracker_committed, uncommitted=dirty[:50],
                      note='commit and tree describe HEAD; with uncommitted changes this checkpoint describes the '
                           'working tree on top of HEAD and must be regenerated after committing' if dirty else ''),
        native=dict(evidence_given=bool(evidence_dirs), runs=native['total'], passed=native['passed'],
                    failed=native_failed, incomplete=native_incomplete, natural_passes=native['natural_passes'],
                    unattributed=[r['name'] for r in unattributed]),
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
    md = [f'# Ashfall checkpoint, pass {cur}', '',
          *([f'- **OPEN development pass {data["open_pass"]}; not an official pass advancement**'] if 'open_pass' in data else []),
          *([f'- Working development pass {data["working_pass"]} (not a closed checkpoint)'] if 'working_pass' in data else []),
          f'- commit `{head}`, tree `{tree}`, compared with `{rev}`',
          *([f'- **UNCOMMITTED**: {len(dirty)} tracked files differ from HEAD (tracker committed: {tracker_committed}); '
             'this describes the working tree on top of that commit. Regenerate after committing.'] if dirty else
            ['- working tree clean: commit and tree are exactly what this checkpoint describes']),
          f'- tracker: {len(rows)} assignments, {len(open_rows)} open; {len(errors)} errors, {len(warnings)} warnings', '',
          '## Release-blocking errors', *([f'- {e}' for e in errors] or ['- none']), '',
          '## Open assignments by workstream (target share)']
    for w, t in data['policy']['allocation'].items():
        md.append(f'- {w} ({t}%): {", ".join(r["id"] for r in open_rows if workstream(r) == w)}')
    md += ['', '## Next actions (least recently worked first)', *[f'- **{a["id"]}** ({a["workstream"]}): {a["next"]}'
                                                                  for a in record['next_actions']],
           '', '## Failed tests in the evidence given', *failed_lines(record, tests),
           '', '## Blockers (failed quality gates)', *([f'- {b["id"]} {b["gate"]}: {b["evidence"]}' for b in blockers] or ['- none recorded']),
           '', '## Warnings', *[f'- {w}' for w in warnings],
           '', '## Permanent and historical requirements',
           f'- {WORKLIST} ({record["requirements"]["historical_items"]} items), docs/ashfall-tracker-policy.md, '
           f'docs/ashfall-current-canon.md, {CONTINUITY}',
           '', '## Evidence branches', *[f'- {b}' for b in record['evidence_branches']]]
    (out / 'CHECKPOINT.md').write_text('\n'.join(md) + '\n')
    return errors


def failed_lines(record, tests):
    n = record['native']
    if not n['evidence_given']:
        return ['- **no evidence directory was given to this checkpoint**: failures are UNKNOWN, not absent. '
                'Pass --evidence with the pass\'s native evidence.']
    lines = [f'- native runs: {n["runs"]} ({n["passed"]} passed, {len(n["failed"])} failed, {len(n["incomplete"])} '
             f'without a complete pass record, {len(n["natural_passes"])} natural); all others diagnostic only']
    lines += [f'- FAILED {f["run"]} ({f["row"] or "no tracker row"}): {f["detail"]}' for f in n['failed']]
    lines += [f'- incomplete {f["run"]}: {f["detail"]}' for f in n['incomplete']]
    lines += [f'- {t["file"]}: {"; ".join(t["failed"])}' for t in tests if t['failed']]
    if not n['runs'] and not tests:
        lines.append('- the evidence given held no native report, exit code, summary.txt or verdict.md: failures UNKNOWN')
    return lines


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument('command', nargs='?', default='audit', choices=['audit', 'checkpoint', 'roadmap'])
    p.add_argument('--require-clean', action='store_true', help='checkpoint: refuse uncommitted tracked changes')
    p.add_argument('--limit', type=int, default=20)
    p.add_argument('--path', type=Path, default=ROOT / 'docs/ashfall-master-tracker.json')
    p.add_argument('--against', default=None, help='git revision of the previous checkpoint')
    p.add_argument('--release', action='store_true')
    p.add_argument('--github', action='store_true', help='print GitHub annotations')
    p.add_argument('--evidence', nargs='*', default=[])
    p.add_argument('--out', type=Path, default=Path('checkpoint'))
    p.add_argument('--strict', action='store_true', help='schema 2: every entry must be converted')
    args = p.parse_args(argv)
    data = json.loads(args.path.read_text())
    rev = args.against or default_rev()
    if args.command == 'roadmap':
        for i, r in enumerate(roadmap(data, args.evidence)[:args.limit], 1):
            print(f'{i:2}. {r["id"]} ({r["workstream"]}, score {r["score"]}): {"; ".join(r["reasons"])}'
                  + (f' [after: {", ".join(r["blocked_by"])}]' if r['blocked_by'] else ''))
            print(f'    next: {r["next"][:200]}')
        return 0
    if args.command == 'checkpoint':
        if args.require_clean and (git('status', '--porcelain', '--untracked-files=no') or '').strip():
            print('refusing: tracked files differ from HEAD; commit first so the checkpoint names the exact commit')
            return 1
        errors = checkpoint(data, rev, args.evidence, args.out)
        print(f'wrote {args.out}/CHECKPOINT.md and checkpoint.json; {len(errors)} errors')
        return bool(errors)
    errors, warnings = full_audit(data, rev, args.release, args.strict)
    print(f"Pass {data['checkpoint']}: {len(data['entries'])} tracked assignments; {len(warnings)} warnings; "
          f"{len(errors)} release-blocking errors (compared with {rev})")
    for item in warnings: print(('::warning::' if args.github else 'WARN: ') + item)
    for item in errors: print(('::error::' if args.github else 'ERROR: ') + item)
    return bool(errors)


if __name__ == '__main__': raise SystemExit(main())
