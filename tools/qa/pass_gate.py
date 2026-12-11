#!/usr/bin/env python3
"""Ashfall development control: mandatory gates before and after every pass, and the dashboard.

    python3 tools/qa/pass_gate.py pre  [--expect COMMIT]
    python3 tools/qa/pass_gate.py post --evidence DIR [DIR ...] [--base REV] [--checkpoint FILE]
    python3 tools/qa/pass_gate.py dashboard
    python3 tools/qa/pass_gate.py handoff [--checkpoint FILE]     # handoff from repository records only

Runs locally with the standard library and git; no network, no CI. Reports go to out/pass-gate/ (ignored by git).
Exit status 1 means the gate failed: do not start (pre) or do not hand off (post) until it passes.

pre: exact commit and clean workspace; all 55 original and 7 maritime assignments present and structurally valid
(master_tracker.py); canon registry anchors (docs/ashfall-canon-registry.json); existing static story guards;
neglect tiers; a ranked task selection (master_tracker.py roadmap).

post (after committing the pass): compares the source changes since the previous tracker checkpoint (--base) with
what the tracker now claims. An implementation date may advance only with real source or content changes, never
from dialogue, documentation, scenarios or reruns alone (those advance last_text_pass / last_evidence_pass). Every
failed, interrupted or incomplete native run in the evidence must be recorded on its row; a recorded failure may
be cleared only by a passing run of the same scenario. Acceptance, natural evidence or a "complete" classification
need a natural native pass. Vanilla replacements and additions in en.po must match the pass's
docs/ashfall-pass<N>-vanilla-revisions.json exactly, replacements against the official baseline text. The
checkpoint must name the exact committed HEAD. Canon records may not change without approved_change; retired terms
in new text are flagged for human review, never rewritten. Every 5th pass needs a balance review and every 10th a
full reconciliation, recorded in the tracker's reviews list.

Neglect tiers on passes since the last implementation (unknown history counts as review):
6 warn, 10 escalate, 15 mandatory review, 20 block. While any row is at block without a documented dependency
(audit.blocked_by) or deferral (audit.deferral: {reason, approved_by}), a pass may not advance implementation on
other rows or add new assignments: discretionary expansion waits.
"""
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import master_tracker as mt  # noqa: E402
import native_results  # noqa: E402

TRACKER = 'docs/ashfall-master-tracker.json'
REGISTRY = 'docs/ashfall-canon-registry.json'
PO = 'games/tbs/text/en.po'
MARITIME = {f'maritime-e{i}' for i in range(1, 8)}
TIERS = ((20, 'block'), (15, 'review'), (10, 'escalate'), (6, 'warn'))
GUARDS = ['tools/dark_story/check_story_contract.py', 'tools/dark_story/check_heart_canon.py']
OUT = ROOT / 'out' / 'pass-gate'
# What may advance an implementation date: anything except these.
NON_IMPLEMENTATION = (re.compile(r'^docs/'), re.compile(r'\.md$'), re.compile(r'^games/tbs/text/en\.po$'),
                      re.compile(r'/scenarios/'), re.compile(r'(^|/)test_[^/]*\.py$'),
                      re.compile(r'^tools/dark_story/effective_catalogue\.json$'))


def git(*args, check=False):
    r = subprocess.run(['git', '-C', str(ROOT), *args], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f'git {" ".join(args)}: {r.stderr.strip()}')
    return r.stdout if r.returncode == 0 else None


def load(path, rev=None):
    text = git('show', f'{rev}:{path}') if rev else (ROOT / path).read_text() if (ROOT / path).exists() else None
    return json.loads(text) if text else None


def workspace():
    status = (git('status', '--porcelain') or '').splitlines()
    return dict(head=(git('rev-parse', 'HEAD') or '').strip(), tree=(git('rev-parse', 'HEAD^{tree}') or '').strip(),
                branch=(git('rev-parse', '--abbrev-ref', 'HEAD') or '').strip(), dirty=[l for l in status if l.strip()])


def impl_age(row, cur):
    a = row.get('audit') or {}
    impl = a.get('last_implementation_pass', row.get('last_known_pass'))
    return None if impl is None else cur - impl


def tier(row, cur):
    if row['status'] == 'accepted':
        return None
    a = row.get('audit') or {}
    age = impl_age(row, cur)
    level = 'review' if age is None else next((t for n, t in TIERS if age >= n), None)
    if level == 'block' and (a.get('blocked_by') or a.get('deferral')):
        return 'deferred'
    return level


def tiers(data):
    return {r['id']: tier(r, data['checkpoint']) for r in data['entries']}


def run_guards():
    out = []
    for g in GUARDS:
        if not (ROOT / g).exists():
            continue
        r = subprocess.run([sys.executable, str(ROOT / g)], cwd=ROOT, capture_output=True, text=True, timeout=300)
        out.append(dict(guard=g, ok=r.returncode == 0, tail=(r.stdout + r.stderr).strip().splitlines()[-1:] or ['']))
    return out


def canon_check(data, reg, base_reg=None):
    """(errors, reviews). Reviews are for a human: possible contradictions, gaps, retired terms."""
    errors, reviews = [], []
    if not reg:
        return [f'{REGISTRY} missing'], reviews
    ids = Counter(r['id'] for r in data['entries'])
    errors += [f'duplicate tracker id {i}' for i, n in ids.items() if n > 1]
    canon = (ROOT / reg['canon_document']).read_text() if (ROOT / reg['canon_document']).exists() else ''
    if not canon:
        errors.append(f'{reg["canon_document"]} missing')
    people = reg['original_characters'] + reg['separate_assignments']
    if len(reg['original_characters']) != 6:
        errors.append(f'canon registry lists {len(reg["original_characters"])} original characters, not six')
    for c in people:
        if c['tracker'] not in ids:
            errors.append(f'character {c["name"]}: tracker row {c["tracker"]} missing')
        if c.get('canon_heading') and c['canon_heading'] not in canon:
            reviews.append(f'character {c["name"]}: heading {c["canon_heading"]!r} no longer in the canon document')
        if not c.get('canon_heading'):
            reviews.append(f'character {c["name"]}: {c.get("canon_gap", "no canon entry")}')
        for p in c.get('protected', []):
            if re.match(r'^[\w./-]+\.(txt|tsv|c|h|json)$', p) and not (ROOT / p).exists():
                errors.append(f'character {c["name"]}: protected file {p} missing')
    for g in reg['geography']:
        for p in g['source']:
            if not (ROOT / p).exists():
                errors.append(f'geography {g["name"]}: source {p} missing')
    for row in data['entries']:
        if row['group'] in ('Settlements', 'Dungeons') and not (ROOT / f'docs/locations/{row["id"]}.json').exists():
            errors.append(f'location {row["id"]}: manifest missing')
    if base_reg:
        for section in ('original_characters', 'separate_assignments', 'geography'):
            new = {x['id']: x for x in reg.get(section, [])}
            for old in base_reg.get(section, []):
                cur = new.get(old['id'])
                if cur is None:
                    errors.append(f'canon record {section}/{old["id"]} removed (needs author approval)')
                elif {k: v for k, v in cur.items() if k != 'approved_change'} != {k: v for k, v in old.items() if k != 'approved_change'} \
                        and not cur.get('approved_change'):
                    errors.append(f'canon record {section}/{old["id"]} changed without approved_change')
        for k in ('approved_decisions', 'retired_terms'):
            lost = [x for x in base_reg.get(k, []) if x not in reg.get(k, [])]
            errors += [f'canon {k} entry removed: {x[:80]}' for x in lost]
    return errors, reviews


def parse_po(text):
    entries, cur, field = {}, {}, None
    for line in (text or '').splitlines() + ['']:
        if not line.strip():
            if cur.get('msgid'):
                entries[cur['msgid']] = cur.get('msgstr', '')
            cur, field = {}, None
            continue
        m = re.match(r'^(msgctxt|msgid|msgstr) "(.*)"$', line)
        if m:
            field = m.group(1)
            cur[field] = m.group(2)
        elif line.startswith('"') and field:
            cur[field] += line[1:-1]
    return entries


def dialogue_changes(base):
    old, new = parse_po(git('show', f'{base}:{PO}')), parse_po((ROOT / PO).read_text())
    replaced = sorted(k for k in new if k in old and new[k] != old[k] and k)
    added = sorted(k for k in new if k not in old)
    removed = sorted(k for k in old if k not in new)
    return dict(replacements=replaced, additions=added, removals=removed, new=new)


def dialogue_check(n, base, changes, reg, substantive=False):
    errors, reviews = [], []
    rec = load(f'docs/ashfall-pass{n}-vanilla-revisions.json')
    if substantive and not changes['replacements']:
        errors.append('standing requirement: a development pass makes meaningful vanilla dialogue replacements; none in en.po')
    if changes['removals']:
        errors.append(f'en.po messages removed: {changes["removals"][:10]}')
    if not (changes['replacements'] or changes['additions']):
        return errors, reviews
    if not rec:
        return errors + [f'en.po changed ({len(changes["replacements"])} replaced, {len(changes["additions"])} added) '
                         f'but docs/ashfall-pass{n}-vanilla-revisions.json is missing'], reviews
    claimed_r = sorted(str(x['id']) for x in rec.get('replacements', []))
    claimed_a = sorted(str(x['id']) for x in rec.get('additions', []))
    if claimed_r != changes['replacements']:
        errors.append(f'vanilla replacements recorded {claimed_r} but en.po replaced {changes["replacements"]}')
    if claimed_a != changes['additions']:
        errors.append(f'additions recorded {claimed_a} but en.po added {changes["additions"]}')
    baseline = parse_po(git('show', f'{rec.get("baseline")}:{PO}')) if rec.get('baseline') else {}
    old = parse_po(git('show', f'{base}:{PO}'))
    for x in rec.get('replacements', []):
        i = str(x['id'])
        if baseline and i in baseline and old.get(i) != baseline[i]:
            errors.append(f'{i}: recorded as a genuine vanilla replacement but the text before this pass was not the '
                          f'official baseline (already revised earlier)')
    for i in changes['replacements'] + changes['additions']:
        for term in reg.get('retired_terms', []):
            if re.search(rf'\b{re.escape(term)}\b', changes['new'].get(i, '')):
                reviews.append(f'message {i} contains retired term {term!r}: human review')
    return errors, reviews


def implementation_files(base):
    files = (git('diff', '--name-only', base, 'HEAD') or '').split()
    return [f for f in files if not any(p.search(f) for p in NON_IMPLEMENTATION)], files


def scenario_key(name):
    return re.sub(r'^(revised|final|retry|v\d+)-|(-retry|-v\d+)$', '', name.split('/')[-1])


def native_check(data, base_data, evidence):
    """Every failed/incomplete run recorded; cleared failures backed by a passing rerun."""
    errors = []
    runs, legacy, by_row, unattributed = mt.native_attribution(data, evidence)
    rows = {r['id']: r for r in data['entries']}
    recorded = {i: {f['run'] for f in (r.get('audit') or {}).get('open_native_failures', [])} for i, r in rows.items()}
    for name, run in sorted(runs.items()):
        if run['outcome'] == 'passed':
            continue
        owner = mt.run_owner(name, set(rows))
        if not owner:
            errors.append(f'native run {name} {run["outcome"]} and matches no tracker row: attribute it (RUN_ALIASES) and record it')
        elif name not in recorded[owner] and name not in rows[owner]['known']:
            errors.append(f'{owner}: native run {name} {run["outcome"]} ({native_results.describe(run)[:80]}) is not recorded '
                          f'in audit.open_native_failures')
    for x in legacy:
        if x['failed']:
            errors.append(f'{x["file"]} reports failures: {"; ".join(x["failed"])[:120]}; record them on their rows')
    passed = {scenario_key(n) for n, r in runs.items() if r['outcome'] == 'passed'}
    for old in (base_data or {}).get('entries', []):
        for f in (old.get('audit') or {}).get('open_native_failures', []):
            new = rows.get(old['id'], {}).get('audit', {})
            if f['run'] in {g['run'] for g in new.get('open_native_failures', [])}:
                continue
            if scenario_key(f['run']) not in passed:
                errors.append(f'{old["id"]}: failure {f["run"]} cleared without a passing run of that scenario in this evidence')
            # History is kept: a cleared failure moves to resolved_native_failures with the run that resolved it.
            if f['run'] not in {g.get('run') for g in new.get('resolved_native_failures', [])}:
                errors.append(f'{old["id"]}: failure {f["run"]} cleared but not kept in audit.resolved_native_failures '
                              f'(record it with resolved_by and pass)')
    natural = {mt.run_owner(n, set(rows)) for n, r in runs.items() if r['outcome'] == 'passed' and r['natural']}
    return errors, runs, natural


def claims_check(data, base_data, impl_files, natural, n):
    errors = []
    base = {r['id']: r for r in (base_data or {}).get('entries', [])}
    advanced = []
    for row in data['entries']:
        old, a = base.get(row['id']), row.get('audit') or {}
        if old is None:
            continue
        oa = old.get('audit') or {}
        for key in ('last_implementation_pass',):
            if (a.get(key) or 0) > (oa.get(key) or 0):
                advanced.append(row['id'])
        if (row.get('last_known_pass') or 0) > (old.get('last_known_pass') or 0) and row['id'] not in advanced \
                and (a.get('last_implementation_pass') or 0) < (row.get('last_known_pass') or 0):
            errors.append(f'{row["id"]}: last_known_pass advanced to {row["last_known_pass"]} without an implementation pass; '
                          f'use last_text_pass or last_evidence_pass for text, documentation and reruns')
        promoted = (row['status'] == 'accepted' and old['status'] != 'accepted') or \
                   (row['evidence_level'] == 'natural' and old['evidence_level'] != 'natural') or \
                   (a.get('classification') == 'complete' and oa.get('classification') != 'complete') or \
                   any(g.get('status') == 'accepted' and old.get('quality_gate', {}).get(k, {}).get('status') != 'accepted'
                       for k, g in row.get('quality_gate', {}).items())
        if promoted and row['id'] not in natural:
            errors.append(f'{row["id"]}: promoted toward acceptance without a natural native pass in the evidence '
                          f'(diagnostic runs never count)')
    if advanced and not impl_files:
        errors.append(f'implementation advanced for {advanced} but only documentation, dialogue, scenarios or tests changed')
    log = {p['pass']: p for p in data.get('passes', [])}
    rec = log.get(n)
    if advanced and not rec:
        errors.append(f'no pass log record for pass {n}')
    elif rec:
        missing = [i for i in advanced if i not in rec['entries']]
        if missing:
            errors.append(f'pass {n} log omits rows whose implementation advanced: {missing}')
        if rec.get('substantive', True) and not impl_files:
            errors.append(f'pass {n} logged as substantive but no implementation files changed')
    return errors, advanced


def legitimate_under_block(base_data, blocked):
    """Work the block never stops: a dependency of a blocked row, or a repair of an open native failure."""
    rows = {r['id']: r for r in base_data['entries']}
    deps = {d for b in blocked for d in (rows[b].get('audit') or {}).get('blocked_by', [])}
    repairs = {i for i, r in rows.items() if (r.get('audit') or {}).get('open_native_failures')}
    return deps | repairs


def row_scope(row_id):
    """Scene-file prefixes that belong to a row, from the campaign and continuity validators; None when unknown."""
    import campaign_validator as cv
    import continuity_validator as nv
    for rid, prefixes in cv.SEGMENTS + nv.OPTIONAL:
        if rid == row_id:
            return prefixes
    return None


def touches(row_id, impl_files):
    scope = row_scope(row_id)
    if scope is None:
        return None
    return any(Path(f).name.startswith(p) for f in impl_files for p in scope)


def neglect_check(base_data, data, advanced, impl_files=None):
    if not base_data:
        return []
    t = tiers(base_data)
    blocked = sorted(i for i, v in t.items() if v == 'block')
    if not blocked:
        return []
    errors = []
    # A blocked row only counts as worked when the pass changed its own source (superficial work elsewhere does not).
    if impl_files is not None:
        for i in advanced:
            if i in blocked and touches(i, impl_files) is False:
                errors.append(f'{i}: implementation claimed but no changed source file belongs to it '
                              f'({", ".join(row_scope(i))}*): superficial changes do not satisfy the neglect block')
        advanced = [i for i in advanced if not (i in blocked and touches(i, impl_files or []) is False)]
    new_rows = sorted({r['id'] for r in data['entries']} - {r['id'] for r in base_data['entries']})
    legit = legitimate_under_block(base_data, blocked)
    discretionary = [i for i in advanced if t.get(i) not in ('block', 'review', 'deferred') and i not in legit]
    if (discretionary or new_rows) and not any(i in blocked for i in advanced):
        errors.append(f'discretionary work ({discretionary + new_rows}) while {len(blocked)} assignments are at the 20-pass '
                      f'block ({", ".join(blocked[:8])}{"..." if len(blocked) > 8 else ""}): work one of them substantively '
                      f'(dependencies and native-failure repairs are always allowed) or record a dependency/deferral')
    return errors


def periodic_check(data, n, strict):
    out = []
    reviews = {(r['pass'], r['kind']) for r in data.get('reviews', [])}
    if n % 5 == 0 and (n, 'balance') not in reviews:
        out.append(f'pass {n}: development balance review not recorded (tracker reviews: {{"pass": {n}, "kind": "balance"}})')
    if n % 10 == 0:
        if (n, 'reconciliation') not in reviews:
            out.append(f'pass {n}: comprehensive reconciliation not recorded (kind "reconciliation")')
        stale = [r['id'] for r in data['entries'] if (r.get('audit') or {}).get('audited_pass', 0) < n - 9]
        if stale:
            out.append(f'pass {n}: rows not re-audited in the last ten passes: {stale[:10]}')
    return out


def checkpoint_check(data, evidence, ws, rev, committed):
    errors = []
    out = OUT / 'checkpoint'
    mt.checkpoint(data, rev, evidence, out)
    rec = json.loads((out / 'checkpoint.json').read_text())
    if rec['commit'] != ws['head'] or not rec['worktree']['clean']:
        errors.append('generated checkpoint does not describe a clean committed HEAD')
    if committed:
        c = json.loads(Path(committed).read_text())
        allowed = {ws['head'], (git('rev-parse', 'HEAD^') or '').strip()}
        if c.get('commit') not in allowed:
            errors.append(f'{committed} names commit {c.get("commit", "")[:10]}, not HEAD {ws["head"][:10]} or its parent')
        elif c.get('commit') != ws['head']:
            only = set((git('diff', '--name-only', 'HEAD^', 'HEAD') or '').split())
            if not only or any(not (f.endswith('checkpoint.json') or f.endswith('CHECKPOINT.md')) for f in only):
                errors.append(f'{committed} names HEAD^, but HEAD changed more than the checkpoint files')
        if c.get('native', {}).get('evidence_given') is False:
            errors.append(f'{committed} was generated without native evidence; failures unknown')
        elif 'native' not in c:
            errors.append(f'{committed} predates native failure ingestion; regenerate with master_tracker.py checkpoint --evidence')
    return errors, rec


VALIDATORS = ('campaign_validator', 'continuity_validator', 'connectivity_validator')


def validator_findings():
    """Findings of the static validators, each with a stable id and an owning tracker row."""
    import campaign_validator
    import continuity_validator
    out = list(campaign_validator.analyse()['findings'])
    out += continuity_validator.analyse()['findings']
    import connectivity_validator
    # The gates use the fast table checks; the terrain walk (C7) runs with connectivity_validator.py directly.
    out += connectivity_validator.analyse(use_terrain=False)['findings']
    return out


def findings_check(data, findings, strict):
    """Tools feed the tracker: every critical finding, and every narrative review item, must be referenced by a row
    (audit.tool_findings). Pre reports them; post fails on critical ones."""
    referenced = {f for r in data['entries'] for f in (r.get('audit') or {}).get('tool_findings', [])}
    ids = {f['id'] for f in findings}
    missing = [f for f in findings if f['id'] not in referenced and f['severity'] in ('critical', 'major', 'review')]
    stale = sorted(referenced - ids)
    errors = [f'{f["id"]} ({f["row"]}): {f["text"][:110]} is not referenced by any tracker row (audit.tool_findings)'
              for f in missing if strict and f['severity'] == 'critical']
    notes = [f'{f["severity"]} {f["id"]} ({f["row"]}) not in the tracker' for f in missing]
    notes += [f'tracker references {i}, which the validators no longer report: confirm it was fixed, then record that' for i in stale]
    return errors, notes


def report(name, sections, errors, reviews):
    OUT.mkdir(parents=True, exist_ok=True)
    md = [f'# Pass gate: {name}', '', f'**{"FAILED" if errors else "PASSED"}**: {len(errors)} errors, {len(reviews)} items for human review', '']
    if errors:
        md += ['## Errors', *[f'- {e}' for e in errors], '']
    if reviews:
        md += ['## Human review (never rewritten automatically)', *[f'- {r}' for r in reviews], '']
    for title, lines in sections:
        md += [f'## {title}', *lines, '']
    path = OUT / f'{name}.md'
    path.write_text('\n'.join(md))
    print('\n'.join(md[:4] + ([f'- {e}' for e in errors][:40])))
    print(f'full report: {path.relative_to(ROOT)}')
    return 1 if errors else 0


def tier_lines(data):
    t = tiers(data)
    cur = data['checkpoint']
    out = []
    for level in ('block', 'review', 'escalate', 'warn', 'deferred'):
        ids = [i for i, v in t.items() if v == level]
        if ids:
            out.append(f'- **{level}** ({len(ids)}): ' + ', '.join(
                f'{i} ({impl_age(next(r for r in data["entries"] if r["id"] == i), cur) if impl_age(next(r for r in data["entries"] if r["id"] == i), cur) is not None else "?"})' for i in ids))
    return out


def cmd_pre(args):
    ws = workspace()
    data = load(TRACKER)
    errors, reviews = [], []
    if ws['dirty'] and not args.allow_dirty:
        errors.append(f'workspace not clean ({len(ws["dirty"])} changes): commit or stash first')
    elif ws['dirty']:
        reviews.append(f'NOT A VALID GATE: run with --allow-dirty on {len(ws["dirty"])} uncommitted changes')
    if args.expect and not ws['head'].startswith(args.expect):
        errors.append(f'HEAD {ws["head"][:12]} is not the expected {args.expect}')
    ids = {r['id'] for r in data['entries']}
    missing = sorted((mt.REQUIRED | MARITIME) - ids)
    if missing:
        errors.append(f'assignments missing: {missing}')
    e, w = mt.full_audit(data, mt.default_rev())
    errors += e
    ce, cr = canon_check(data, load(REGISTRY))
    errors += ce; reviews += cr
    guards = run_guards()
    errors += [f'guard {g["guard"]} failed: {g["tail"][0]}' for g in guards if not g['ok']]
    fe, fnotes = findings_check(data, validator_findings(), strict=False)
    reviews += [n for n in fnotes if n.startswith('critical') or n.startswith('review')]
    blocked = [i for i, v in tiers(data).items() if v == 'block']
    ranked = mt.roadmap(data)
    sel = [r for r in ranked if r['id'] in blocked] or ranked
    n = data.get('open_pass', data['checkpoint'] + 1)
    sections = [
        ('Workspace', [f'- branch `{ws["branch"]}`, HEAD `{ws["head"]}`, tree `{ws["tree"]}`, clean: {not ws["dirty"]}']),
        ('Static guards', [f'- {g["guard"]}: {"ok" if g["ok"] else "FAILED"} ({g["tail"][0][:120]})' for g in guards]),
        ('Neglect tiers (passes since last implementation)', tier_lines(data)),
        ('Task selection', [f'- discretionary expansion is BLOCKED: {len(blocked)} assignments at 20+ passes without a '
                            f'dependency or deferral; this pass must advance one of them' if blocked else '- no block in force']
         + [f'{k}. **{r["id"]}** (score {r["score"]}; {"; ".join(r["reasons"])}): {r["next"][:160]}'
            for k, r in enumerate(sel[:10], 1)]),
        ('Validator findings not yet in the tracker', [f'- {x}' for x in fnotes] or ['- none']),
        ('Periodic duties for pass ' + str(n), [f'- {x}' for x in periodic_check(data, n, False)] or ['- none this pass']),
        ('Tracker warnings', [f'- {x}' for x in w]),
    ]
    return report(f'pre-{n}', sections, errors, reviews)


def cmd_post(args):
    ws = workspace()
    data = load(TRACKER)
    n = data['checkpoint']
    if 'open_pass' in data:
        print(f'Cannot close pass gate: development pass {data["open_pass"]} is still open; official checkpoint {n}')
        return 1
    base = args.base or mt.default_rev()
    base_data = load(TRACKER, base)
    errors, reviews = [], []
    if ws['dirty']:
        errors.append(f'workspace not clean ({len(ws["dirty"])} changes): commit the pass first')
    if base_data and base_data['checkpoint'] >= n:
        errors.append(f'tracker checkpoint {n} did not advance from {base_data["checkpoint"]} at {base[:10]}')
    e, w = mt.full_audit(data, base)
    errors += e
    impl_files, files = implementation_files(base)
    ne, runs, natural = native_check(data, base_data, args.evidence)
    errors += ne
    ce, advanced = claims_check(data, base_data, impl_files, natural, n)
    errors += ce
    errors += neglect_check(base_data, data, advanced, impl_files)
    changes = dialogue_changes(base)
    rec = {p['pass']: p for p in data.get('passes', [])}.get(n, {})
    de, dr = dialogue_check(n, base, changes, load(REGISTRY) or {}, substantive=bool(advanced) or rec.get('substantive', False))
    errors += de; reviews += dr
    ke, kr = canon_check(data, load(REGISTRY), load(REGISTRY, base))
    errors += ke; reviews += kr
    errors += periodic_check(data, n, True)
    fe, fnotes = findings_check(data, validator_findings(), strict=True)
    errors += fe
    import continuity_validator
    narrative, removed = continuity_validator.check(base)
    reviews += narrative
    errors += [f'message removed: {r}' for r in removed]
    guards = run_guards()
    errors += [f'guard {g["guard"]} failed: {g["tail"][0]}' for g in guards if not g['ok']]
    cp_errors, rec = checkpoint_check(data, args.evidence, ws, base, args.checkpoint)
    errors += cp_errors
    s = native_results.summary(runs, [])
    sections = [
        ('Workspace', [f'- HEAD `{ws["head"]}`, compared with `{base}`']),
        ('Source changes', [f'- {len(files)} files changed; {len(impl_files)} count as implementation',
                            *[f'  - {f}' for f in impl_files[:30]]]),
        ('Implementation advanced', [f'- {", ".join(advanced) or "none"}']),
        ('Dialogue', [f'- vanilla replacements: {len(changes["replacements"])} {changes["replacements"][:20]}',
                      f'- additions: {len(changes["additions"])} {changes["additions"][:20]}']),
        ('Native evidence', [f'- {s["total"]} runs: {s["passed"]} passed, {len(s["failed"])} failed, {len(s["incomplete"])} '
                             f'incomplete; natural passes {len(s["natural_passes"])} (everything else is diagnostic only)',
                             *[f'- FAILED {x}' for x in s['failed']], *[f'- incomplete {x}' for x in s['incomplete']]]),
        ('Checkpoint', [f'- generated for `{rec["commit"]}` (clean: {rec["worktree"]["clean"]}) in out/pass-gate/checkpoint']),
        ('Tracker warnings', [f'- {x}' for x in w]),
    ]
    return report(f'post-{n}', sections, errors, reviews)


def criteria(row, manifests):
    if (ROOT / f'docs/locations/{row["id"]}.json').exists():
        return f'{manifests.get(row["id"], 0)} open manifest items'
    return 'no written acceptance criteria'


def closeness(row, manifests):
    a = row.get('audit') or {}
    score = {'complete': 100, 'experimentally_verified': 60, 'partial': 30, 'implemented_unverified': 20}.get(a.get('classification'), 0)
    # Rows without a location manifest have no written acceptance criteria yet: that is distance too.
    open_items = manifests.get(row['id'], 0) if (ROOT / f'docs/locations/{row["id"]}.json').exists() else 15
    return score - 10 * len(a.get('open_native_failures', [])) - open_items


def cmd_dashboard(args):
    data = load(TRACKER)
    cur = data['checkpoint']
    import location_manifest
    _, open_items = location_manifest.audit(data)
    manifests = Counter(o.split(' ')[0] for o in open_items)
    t = tiers(data)
    lines = ['| assignment | workstream | class | impl | evidence | text | age | tier | failures | manifest open | after |',
             '|---|---|---|---|---|---|---|---|---|---|---|']
    for r in sorted(data['entries'], key=lambda r: (mt.workstream(r), r['id'])):
        a = r.get('audit') or {}
        age = impl_age(r, cur)
        lines.append(f'| {r["id"]} | {mt.workstream(r)} | {a.get("classification", "?")} | {a.get("last_implementation_pass")} | '
                     f'{a.get("last_evidence_pass")} | {a.get("last_text_pass")} | {age if age is not None else "?"} | {t[r["id"]] or ""} | '
                     f'{len(a.get("open_native_failures", []))} | {manifests.get(r["id"], "")} | {", ".join(a.get("blocked_by", []))} |')
    close = sorted((r for r in data['entries'] if r['status'] != 'accepted'), key=lambda r: -closeness(r, manifests))[:10]
    window = [p for p in data.get('passes', []) if p.get('substantive', True)][-12:]
    rows = {r['id']: r for r in data['entries']}
    share = Counter(Counter(mt.workstream(rows[i]) for i in p['entries'] if i in rows).most_common(1)[0][0]
                    for p in window if any(i in rows for i in p['entries']))
    alloc = [f'- {w}: {round(100 * share[w] / max(1, sum(share.values())))}% of the last {sum(share.values())} substantive passes '
             f'(target {t_}%)' for w, t_ in data['policy']['allocation'].items()]
    md = [f'# Ashfall development dashboard, pass {cur}', '',
          f'{len(data["entries"])} assignments ({len(data["entries"]) - len(MARITIME & set(rows))} original, '
          f'{len(MARITIME & set(rows))} maritime); {sum(1 for r in data["entries"] if r["status"] == "accepted")} accepted with natural evidence.', '',
          '## Closest to genuine completion', *[f'- {r["id"]}: {r["audit"]["classification"]}, '
                                                 f'{criteria(r, manifests)}, {len(r["audit"].get("open_native_failures", []))} failures; next: {r["audit"].get("next_step", r["next"])[:120]}'
                                                 for r in close], '',
          '## Rolling allocation', *alloc, '', '## Neglect tiers', *tier_lines(data), '', '## All assignments', *lines]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'dashboard.md').write_text('\n'.join(md) + '\n')
    print('\n'.join(md[:20]))
    print(f'full dashboard: out/pass-gate/dashboard.md')
    return 0


def cmd_handoff(args):
    """A handoff written from the repository's records only: tracker, git, checkpoint, gates and validators."""
    data = load(TRACKER)
    ws = workspace()
    cur = data['checkpoint']
    rows = data['entries']
    t = tiers(data)
    log = {p['pass']: p for p in data.get('passes', [])}.get(cur, {})
    cp = Path(args.checkpoint) if args.checkpoint else None
    cpd = json.loads(cp.read_text()) if cp and cp.exists() else None
    fails = [(r['id'], f) for r in rows for f in (r.get('audit') or {}).get('open_native_failures', [])]
    md = [f'# Ashfall handoff, pass {cur} (generated from repository records)', '',
          f'- branch `{ws["branch"]}`, HEAD `{ws["head"]}`, tree `{ws["tree"]}`, clean: {not ws["dirty"]}',
          f'- checkpoint: {("`" + cpd["commit"] + "`, native evidence given: " + str(cpd.get("native", {}).get("evidence_given"))) if cpd else "not given (pass --checkpoint)"}',
          f'- pass {cur} log: {", ".join(log.get("entries", [])) or "no record"} (substantive: {log.get("substantive")})',
          f'- {len(rows)} assignments, {sum(1 for r in rows if r["status"] == "accepted")} accepted with natural evidence', '',
          '## Open native failures (kept until a passing rerun; history in resolved_native_failures)',
          *([f'- {i}: {f["run"]} (pass {f["pass"]}): {f.get("error", "")[:100]}' for i, f in fails] or ['- none']), '',
          '## Neglect tiers', *tier_lines(data), '',
          '## Next actions (ranked by master_tracker.py roadmap)',
          *[f'{k}. {r["id"]}: {r["next"][:150]}' for k, r in enumerate(mt.roadmap(data)[:12], 1)], '',
          '## Human decisions pending',
          *[f'- {r["id"]}: {", ".join(b for b in (r.get("audit") or {}).get("blocked_by", []) if ":" in b or "recovery" in b)}'
            for r in rows if any(":" in b or "recovery" in b for b in (r.get("audit") or {}).get("blocked_by", []))], '',
          '## Commands for the next pass', '```',
          f'python3 tools/qa/pass_gate.py pre --expect {ws["head"][:10]}',
          'python3 tools/qa/master_tracker.py checkpoint --require-clean --evidence <dirs> --out <dir>',
          'python3 tools/qa/pass_gate.py post --evidence <dirs> --checkpoint <dir>/checkpoint.json',
          'python3 tools/qa/pass_gate.py handoff --checkpoint <dir>/checkpoint.json', '```']
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f'handoff-{cur}.md').write_text('\n'.join(md) + '\n')
    print('\n'.join(md))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('pre'); a.add_argument('--expect'); a.add_argument('--allow-dirty', action='store_true',
                                                                           help='report only; the result is not a valid gate')
    a = sub.add_parser('post'); a.add_argument('--evidence', nargs='+', required=True); a.add_argument('--base')
    a.add_argument('--checkpoint', help='the checkpoint.json being handed off, to verify its commit')
    sub.add_parser('dashboard')
    a = sub.add_parser('handoff'); a.add_argument('--checkpoint')
    args = p.parse_args(argv)
    return dict(pre=cmd_pre, post=cmd_post, dashboard=cmd_dashboard, handoff=cmd_handoff)[args.cmd](args)


if __name__ == '__main__':
    sys.exit(main())
