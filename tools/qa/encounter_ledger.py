#!/usr/bin/env python3
"""Read-only continuity preflight. Source fingerprints force review, not automated rewrites.
This does not prove complete campaign coverage, path reachability, dialogue quality or visual acceptance.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
LEDGER = ROOT / 'docs/narrative/encounters.json'

def audit(data, root=ROOT):
    errors = []
    flags = (root / 'games/tbs/include/flags.h').read_text()
    beats = json.loads((root / 'docs/narrative/beats.json').read_text())
    beat_ids = {b['id'] for t in beats['threads'] for b in t['beats']}
    seen = set()
    for row in data['meetings']:
        ident = row['id']
        if ident in seen:
            errors.append(f'{ident}: duplicate')
        seen.add(ident)
        if len(set(row['participants'])) < 2 or set(row['participants']) - set(data['characters']):
            errors.append(f'{ident}: unknown or insufficient participants')
        for field in ('knowledge_and_branch_limits', 'relationship_after', 'isaac_participation', 'review'):
            if not row.get(field):
                errors.append(f'{ident}: missing {field}')
        if row.get('beat_id') and row['beat_id'] not in beat_ids:
            errors.append(f'{ident}: unknown beat')
        for flag, value in row['state_flags'].items():
            found = re.search(r'^#define\s+' + re.escape(flag) + r'\s+(0x[0-9a-fA-F]+)', flags, re.M)
            if not found or int(found[1], 16) != int(value, 16):
                errors.append(f'{ident}: review changed flag {flag}')
        for ref in row['source']:
            path = root / 'games/tbs/src/scene' / ref['scene']
            m = re.search(r'^static\s+\w+\s+' + re.escape(ref['function']) + r'\([^;\n]*\)\s*\{.*?^}', path.read_text(), re.M | re.S) if path.exists() else None
            if not m or hashlib.sha256(m[0].encode()).hexdigest() != ref['sha256']:
                errors.append(f'{ident}: review changed source {ref["scene"]}:{ref["function"]}')
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--character', help='Filter printed encounter history by developer ID')
    args = parser.parse_args()
    data = json.loads(LEDGER.read_text())
    errors = audit(data)
    for row in data['meetings']:
        if args.character and args.character not in row['participants']:
            continue
        print(f'{row["id"]}: {row["location"]} | {row["kind"]} | {row["isaac_participation"]}')
        if row.get('issue'):
            print('  OPEN: ' + row['issue'])
    print(f'{len(data["meetings"])} indexed encounters/groups; {len(errors)} source/structure errors; coverage incomplete.')
    for e in errors:
        print('ERROR: ' + e)
    return bool(errors)

if __name__ == '__main__':
    raise SystemExit(main())
