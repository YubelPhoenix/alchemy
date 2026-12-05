#!/usr/bin/env python3
"""Validate permanent coverage and list overdue or unconfirmed work. Never upgrades acceptance."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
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

def main():
    p=argparse.ArgumentParser();p.add_argument('--path',type=Path,default=ROOT/'docs/ashfall-master-tracker.json');args=p.parse_args()
    data=json.loads(args.path.read_text());errors,warnings=audit(data)
    print(f"Pass {data['checkpoint']}: {len(data['entries'])} tracked assignments; {len(warnings)} rotation warnings; {len(errors)} structural errors")
    for item in warnings: print('ROTATE:',item)
    for item in errors: print('ERROR:',item)
    return bool(errors)

if __name__=='__main__': raise SystemExit(main())
