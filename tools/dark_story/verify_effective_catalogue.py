#!/usr/bin/env python3
"""Validate materialized dialogue without rerunning the raw-catalogue writer.
Existing IDs, including the historical interior null slot, must stay fixed.
Every TSV row must match by ID (numeric rows) or unique context (N rows).
Any documented private override must be exact, not a wildcard exemption.
"""
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from dark_story_rewrite import decode_msgstr, load_replacements, validate, validate_dark_message_references

def parse_catalogue(text):
    ids = {}; contexts = defaultdict(list); nulls = []
    for block in re.split(r'\n\s*\n', text):
        match = re.search(r'^msgctxt "([^"\n]+)"\nmsgid "([0-9]{5})"$', block, re.M)
        if not match: continue
        ctx, key = match.groups(); i = int(key)
        if i in ids: raise ValueError(f'duplicate message ID {i}')
        value = decode_msgstr(block); ids[i] = (ctx, value)
        contexts[ctx].append((i, value))
        if 'alchemy-null' in block: nulls.append(i)
    if list(ids) != list(range(len(ids))) or not ids:
        raise ValueError('non-contiguous or unordered message IDs')
    if any(len(v) != 1 for k,v in contexts.items() if k != 'message'):
        raise ValueError('duplicate named message context')
    if nulls != [11347] or ids[11347] != ('message',''):
        raise ValueError('historical null slot moved, changed or duplicated')
    return ids, contexts

def verify(text, replacements, override):
    ids, contexts = parse_catalogue(text); used = set(); checked = 0
    for key, (context, desired) in replacements.items():
        if key.startswith('N'):
            hits = contexts.get(context, [])
            if len(hits) != 1: raise ValueError(f'{key}: expected one {context}')
            _, actual = hits[0]
        else:
            ctx, actual = ids.get(int(key), (None,None))
            if ctx != context: raise ValueError(f'{key}: context mismatch {ctx} != {context}')
        if actual != desired:
            row = override.get(key)
            if row != {'context': context, 'tsv': desired, 'effective': actual}:
                raise ValueError(f'{key} {context}: unapproved effective text drift')
            used.add(key)
        validate(key, desired, actual); checked += 1
    if used != set(override): raise ValueError('unused or stale effective override')
    return {'message_count': len(ids), 'tsv_rows_verified': checked, 'exact_overrides': sorted(used), 'null_id': 11347}

def main():
    import os
    os.chdir(ROOT)
    p=argparse.ArgumentParser();p.add_argument('--report', type=Path);a=p.parse_args()
    text=(ROOT/'games/tbs/text/en.po').read_text(encoding='utf-8')
    overrides=json.loads((ROOT/'tools/dark_story/effective_catalogue.json').read_text())['overrides']
    report=verify(text,load_replacements(),overrides)
    validate_dark_message_references(text)
    print(json.dumps(report,indent=2))
    if a.report:a.report.write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
