"""Schema 2 of the master tracker: one authority for assignment status.

An entry is converted when it has a `development` block; master_tracker.py keeps its legacy checks for the rest,
so migration can go entry by entry. Strict mode (--strict, or `"schema": 2` at the top level) also fails on any
entry that is not converted yet.

Fields a converted entry must have (docs/STATUS.md and the board are generated from them):
  owner          primary owner: Author, GPT or Claude; contributors: optional list of the others
  development    {"state": active | deferred | complete, "since", "round", "commit"}
  release        {"state": pending | verified | accepted, "since", "evidence": [...], "signoff": "Author" | null}
  requirements   [{"id", "text", "kind": D | N | R, "status": open | met | deferred | retired,
                   "checklist": optional acceptance checklist id, "evidence": [...]}]
                 D is development work; N (natural native run) and R (author review) are release work.
  history        append-only [{"date", "round", "who", "commit", "change"}]
  regressions    append-only [{"date", "commit", "symptom", "evidence": [...], "reopens": [requirement ids]}]

Rules checked against the tracker at a base revision (the PR's base, or the previous checkpoint):
  - nothing in history, regressions or evidence is removed or rewritten;
  - leaving development `complete` or release `accepted`, or a requirement going back from met/retired to open,
    needs a new regressions item that names what it reopens and carries evidence;
  - an owner change needs a new history item that says so.
"""
OWNERS = {'Author', 'GPT', 'Claude'}
DEV = {'active', 'deferred', 'complete'}
REL = {'pending', 'verified', 'accepted'}
KINDS = {'D', 'N', 'R'}
REQ = {'open', 'met', 'deferred', 'retired'}
CLOSED_REQ = {'met', 'retired'}


def converted(row):
    return isinstance(row.get('development'), dict)


def _nonempty(x):
    return isinstance(x, str) and x.strip() != ''


def entry_errors(row):
    """Shape and internal consistency of one converted entry."""
    e, ident = [], row.get('id', '?')
    if row.get('owner') not in OWNERS:
        e.append(f'{ident}: owner must be one of {sorted(OWNERS)} (shared work: a primary owner plus contributors)')
    contrib = row.get('contributors', [])
    if not isinstance(contrib, list) or any(c not in OWNERS or c == row.get('owner') for c in contrib):
        e.append(f'{ident}: contributors must be other owners than the primary owner')
    dev, rel = row.get('development', {}), row.get('release')
    if dev.get('state') not in DEV or not _nonempty(dev.get('since')):
        e.append(f'{ident}: development needs a state in {sorted(DEV)} and a since date')
    if not isinstance(rel, dict) or rel.get('state') not in REL or not _nonempty(rel.get('since')):
        e.append(f'{ident}: release needs a state in {sorted(REL)} and a since date')
        rel = {}
    if rel.get('state') == 'accepted' and (rel.get('signoff') != 'Author' or not rel.get('evidence')):
        e.append(f'{ident}: release accepted needs the author\'s signoff and evidence')
    reqs = row.get('requirements')
    if not isinstance(reqs, list):
        return e + [f'{ident}: requirements must be a list']
    seen = set()
    for r in reqs:
        rid = r.get('id')
        if not _nonempty(rid) or rid in seen:
            e.append(f'{ident}: requirement ids must be unique and non-empty ({rid!r})')
        seen.add(rid)
        if r.get('kind') not in KINDS or r.get('status') not in REQ or not _nonempty(r.get('text')):
            e.append(f'{ident}/{rid}: requirement needs text, kind {sorted(KINDS)} and status {sorted(REQ)}')
        if r.get('status') == 'met' and not r.get('evidence'):
            e.append(f'{ident}/{rid}: a met requirement needs evidence')
    if dev.get('state') == 'complete' and any(r.get('kind') == 'D' and r.get('status') == 'open' for r in reqs):
        e.append(f'{ident}: development complete but development (D) requirements are still open')
    if dev.get('state') == 'deferred' and any(r.get('status') == 'open' and r.get('kind') in {'D', 'N'} for r in reqs):
        e.append(f'{ident}: deferred entries keep their requirements as deferred, not open')
    if rel.get('state') == 'accepted' and any(r.get('status') == 'open' for r in reqs):
        e.append(f'{ident}: release accepted but requirements are still open')
    for key in ('history', 'regressions'):
        if not isinstance(row.get(key, []), list):
            e.append(f'{ident}: {key} must be a list')
    if not row.get('history'):
        e.append(f'{ident}: history needs at least the conversion record')
    for g in row.get('regressions', []):
        if not _nonempty(g.get('symptom')) or not g.get('evidence') or not g.get('reopens') or not _nonempty(g.get('commit')):
            e.append(f'{ident}: a regression needs commit, symptom, evidence and the ids it reopens')
    return e


def _prefix_kept(old, new):
    return isinstance(new, list) and len(new) >= len(old) and new[:len(old)] == old


def change_errors(old, new):
    """Rules that compare a converted entry with its earlier self."""
    e, ident = [], new.get('id', '?')
    if not converted(old):
        return e
    for key in ('history', 'regressions'):
        if not _prefix_kept(old.get(key, []), new.get(key, [])):
            e.append(f'{ident}: {key} is append-only; earlier items were removed or changed')
    added = new.get('regressions', [])[len(old.get('regressions', [])):]
    reopened = {i for g in added for i in (g.get('reopens') or [])}
    od, nd = old['development'].get('state'), new.get('development', {}).get('state')
    if od == 'complete' and nd != 'complete' and 'development' not in reopened:
        e.append(f'{ident}: development went from complete to {nd} without a regression that reopens "development"')
    orl, nrl = old.get('release', {}).get('state'), new.get('release', {}).get('state')
    if orl == 'accepted' and nrl != 'accepted' and 'release' not in reopened:
        e.append(f'{ident}: release left accepted without a regression that reopens "release"')
    oreq = {r.get('id'): r for r in old.get('requirements', [])}
    nreq = {r.get('id'): r for r in new.get('requirements', [])}
    for rid, r in oreq.items():
        if rid not in nreq:
            e.append(f'{ident}/{rid}: requirement removed (retire it instead)')
            continue
        if r.get('status') in CLOSED_REQ and nreq[rid].get('status') == 'open' and rid not in reopened:
            e.append(f'{ident}/{rid}: {r["status"]} requirement reopened without a regression naming it')
        if not _prefix_kept(r.get('evidence', []), nreq[rid].get('evidence', [])):
            e.append(f'{ident}/{rid}: evidence is append-only')
    if not _prefix_kept(old.get('release', {}).get('evidence', []), new.get('release', {}).get('evidence', [])):
        e.append(f'{ident}: release evidence is append-only')
    if old.get('owner') != new.get('owner'):
        new_hist = new.get('history', [])[len(old.get('history', [])):]
        if not any('owner' in str(h.get('change', '')).lower() for h in new_hist):
            e.append(f'{ident}: owner changed from {old.get("owner")} to {new.get("owner")} without a history record')
    return e


def audit(data, old_data=None, strict=False):
    """Errors and warnings for schema 2. old_data: the tracker at the base revision, or None."""
    errors, warnings = [], []
    rows = data['entries']
    strict = strict or data.get('schema') == 2
    legacy = [r['id'] for r in rows if not converted(r)]
    if legacy:
        (errors if strict else warnings).append(
            f'{len(legacy)} of {len(rows)} entries not yet converted to schema 2' + (f': {", ".join(legacy[:8])}…' if strict else ''))
    for r in rows:
        if converted(r):
            errors += entry_errors(r)
    if old_data:
        old = {r['id']: r for r in old_data['entries']}
        for r in rows:
            if r['id'] in old and converted(r):
                if not converted(old[r['id']]):
                    continue
                errors += change_errors(old[r['id']], r)
            elif r['id'] in old and converted(old[r['id']]) and not converted(r):
                errors.append(f'{r["id"]}: converted entry went back to the legacy format')
    return errors, warnings


def pr_body_errors(body, changed_files, tracker_path='docs/ashfall-master-tracker.json'):
    """A PR that changes games/ must change the tracker, or justify `tracker: no change: <reason>`."""
    if not any(f.startswith('games/') for f in changed_files) or tracker_path in changed_files:
        return []
    import re
    m = re.search(r'tracker:\s*no change\s*[:\-–]\s*(.+)', body or '', re.I)
    reason = (m.group(1).strip() if m else '')
    if len(reason.split()) < 4:
        return ['games/ changed without a tracker update; add "tracker: no change: <reason of four or more words>" '
                'to the PR description, or update the tracker']
    return []


def main(argv=None):
    """CI on a pull request: the PR-description rule. Reads the event payload GitHub provides."""
    import json
    import os
    import subprocess
    event = json.loads(open(os.environ['GITHUB_EVENT_PATH']).read()) if os.environ.get('GITHUB_EVENT_PATH') else {}
    pr = event.get('pull_request')
    if not pr:
        print('not a pull request; PR-description rule skipped')
        return 0
    base = pr['base']['sha']
    files = subprocess.run(['git', 'diff', '--name-only', f'{base}...HEAD'], capture_output=True, text=True,
                           check=True).stdout.split()
    errors = pr_body_errors(pr.get('body') or '', files)
    for e in errors:
        print('::error::' + e)
    print(f'PR description rule: {len(files)} changed files, {len(errors)} errors')
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
