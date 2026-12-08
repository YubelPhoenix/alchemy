#!/usr/bin/env python3
"""Location acceptance manifests: one per original settlement and dungeon.

    python3 location_manifest.py check            validate every manifest
    python3 location_manifest.py init             write a manifest for each tracker location lacking one

A manifest (docs/locations/<tracker id>.json) records what a location is for
and what proves it works, in the five gates of the tracker policy
(architecture, visual presentation, gameplay, narrative, native verification).
A compiled or diagnostic feature never completes a location: acceptance
needs every field answered, every required native test passed with its
evidence, and no open visual finding.

Field values: a non-empty answer, or "OPEN: <what would settle it>". Lists may
be empty only where the location truly has none, written as ["none"].
native_tests: [{"test": ..., "kind": "natural|diagnostic|host|static", "status":
"passed|failed|pending", "evidence": "<path or run>"}]; visual_findings:
[{"finding": ..., "status": "open|resolved", "evidence": ...}].
"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRACKER = ROOT / 'docs/ashfall-master-tracker.json'
DIR = ROOT / 'docs/locations'
GROUPS = {'Settlements', 'Dungeons'}
FIELDS = {
    'purpose': 'architecture', 'player_objective': 'gameplay', 'why_the_party_visits': 'narrative',
    'entrances': 'gameplay', 'exits': 'gameplay', 'required_progression': 'gameplay',
    'quest_and_puzzle_dependencies': 'gameplay', 'npc_interactions': 'narrative', 'encounters': 'gameplay',
    'rewards': 'gameplay', 'environmental_animations': 'visual_presentation',
    'narrative_connections': 'narrative', 'persistence': 'native_verification',
    'architecture_review': 'architecture',
}


def is_open(v):
    if isinstance(v, list):
        return not v or any(is_open(x) for x in v)
    return not isinstance(v, str) or not v.strip() or v.strip().upper().startswith('OPEN')


def check_one(m, row):
    """(errors, open items) for one manifest against its tracker row."""
    errors, open_items = [], []
    ident = row['id']
    if m.get('id') != ident:
        errors.append(f'{ident}: manifest id {m.get("id")!r} does not match')
    for f, gate in FIELDS.items():
        if f not in m:
            errors.append(f'{ident}: manifest lacks {f}')
        elif is_open(m[f]):
            open_items.append(f'{ident} [{gate}] {f}: {m[f] if isinstance(m[f], str) else "open"}')
    tests = m.get('native_tests')
    if not isinstance(tests, list):
        errors.append(f'{ident}: native_tests must be a list')
        tests = []
    for t in tests:
        if t.get('status') not in ('passed', 'failed', 'pending') or t.get('kind') not in ('natural', 'diagnostic', 'host', 'static'):
            errors.append(f'{ident}: native test {t.get("test")!r} needs kind and status')
        elif t['status'] == 'passed' and not str(t.get('evidence', '')).strip():
            errors.append(f'{ident}: native test {t["test"]!r} passed with no evidence')
        elif t['status'] != 'passed':
            open_items.append(f'{ident} [native_verification] test {t["test"]}: {t["status"]}')
    if not any(t.get('kind') == 'natural' for t in tests):
        open_items.append(f'{ident} [native_verification] no natural playthrough test listed')
    for v in m.get('visual_findings', []):
        if v.get('status') != 'resolved':
            open_items.append(f'{ident} [visual_presentation] finding: {v.get("finding")}')
    accepted = row['status'] == 'accepted' or any(g.get('status') == 'accepted' for g in row.get('quality_gate', {}).values())
    if row['status'] == 'accepted' and open_items:
        errors.append(f'{ident}: accepted with {len(open_items)} open manifest items')
    for gate, item in row.get('quality_gate', {}).items():
        if item.get('status') == 'accepted':
            gate_open = [o for o in open_items if f'[{gate}]' in o]
            if gate_open:
                errors.append(f'{ident}: {gate} accepted with open manifest items: {gate_open[0]}')
    return errors, open_items, accepted


def audit(tracker=None):
    data = tracker or json.loads(TRACKER.read_text())
    errors, open_items = [], []
    for row in data['entries']:
        if row['group'] not in GROUPS:
            continue
        p = DIR / f"{row['id']}.json"
        if not p.exists():
            errors.append(f"{row['id']}: no location manifest ({p.name} in docs/locations)"); continue
        try:
            m = json.loads(p.read_text())
        except ValueError as e:
            errors.append(f"{row['id']}: manifest is not valid JSON: {e}"); continue
        e, o, _ = check_one(m, row)
        errors += e; open_items += o
    # The author requires a review of every original addition after Dunforge.
    # The inventory is a scope gate, not evidence of finished architecture.
    import retrospective_locations as retrospective
    try:
        inventory = json.loads(retrospective.REVIEW.read_text())
        errors += retrospective.check(inventory, retrospective.current_maps(),
                                      {r['id'] for r in data['entries']})
    except (OSError, ValueError, KeyError) as exc:
        errors.append(f'retrospective review inventory unreadable: {exc}')
    return errors, open_items


def init(data):
    DIR.mkdir(parents=True, exist_ok=True); made = []
    for row in data['entries']:
        p = DIR / f"{row['id']}.json"
        if row['group'] not in GROUPS or p.exists():
            continue
        m = dict(id=row['id'], name=row['name'], group=row['group'],
                 tracker_known=row['known'], tracker_next=row['next'])
        for f in FIELDS:
            m[f] = 'OPEN: not yet recorded; fill from the location source and design review'
        m['native_tests'] = [dict(test='natural arrival-to-completion playthrough, save and reload', kind='natural',
                                  status='pending', evidence='')]
        m['visual_findings'] = [dict(finding='location-specific visual review not yet done', status='open', evidence='')]
        p.write_text(json.dumps(m, indent=1, ensure_ascii=False) + '\n'); made.append(p.name)
    return made


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=['check', 'init'])
    ap.add_argument('--show-open', action='store_true')
    a = ap.parse_args(argv)
    data = json.loads(TRACKER.read_text())
    if a.command == 'init':
        made = init(data); print(f'wrote {len(made)} manifests: {", ".join(made)}'); return 0
    errors, open_items = audit(data)
    print(f'{sum(r["group"] in GROUPS for r in data["entries"])} locations: {len(errors)} errors, '
          f'{len(open_items)} open items (open items block acceptance, not development)')
    for o in open_items if a.show_open else []:
        print('OPEN:', o)
    for e in errors:
        print('ERROR:', e)
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
