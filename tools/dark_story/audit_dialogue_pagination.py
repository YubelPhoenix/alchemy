#!/usr/bin/env python3
"""Read-only full-catalogue pagination audit; not a mass text rewriter.

Plain paginated prose is scored for sentence continuations. Special-control
messages are explicitly counted as manual-review coverage, never rewritten.
Use --baseline to reject newly introduced short continuation pages relative to
an earlier catalogue. Existing intentional or unreviewed pages are not a pass.
"""
import argparse
import csv
import json
from pathlib import Path
import sys
from verify_effective_catalogue import parse_catalogue
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ashfall_devkit' / 'quest'))
from dialogue_pagination import issues, plain_body


def scan(text):
    ids, _ = parse_catalogue(text)
    findings = []
    plain = special = 0
    for id_, (context, body) in ids.items():
        if '{page_break}' not in body:
            continue
        if plain_body(body) is None:
            special += 1
            continue
        plain += 1
        for page, reason in issues(body):
            findings.append((id_, context, page, reason, body))
    return {'catalogue_messages': len(ids), 'plain_paginated_messages': plain,
            'special_control_paginated_messages_needing_manual_review': special,
            'flagged_messages': len({r[0] for r in findings}),
            'short_continuation_pages': sum(r[3] == 'short_continuation' for r in findings),
            'other_continuation_pages': sum(r[3] == 'sentence_continuation' for r in findings)}, findings


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('catalogue', type=Path)
    p.add_argument('--report', type=Path)
    p.add_argument('--baseline', type=Path)
    args = p.parse_args()
    summary, findings = scan(args.catalogue.read_text(encoding='utf-8'))
    if args.report:
        with args.report.open('w', encoding='utf-8', newline='') as f:
            w = csv.writer(f, delimiter='\t')
            w.writerow(['id', 'context', 'page', 'issue', 'text'])
            w.writerows(findings)
    if args.baseline:
        _, old = scan(args.baseline.read_text(encoding='utf-8'))
        existing = set(old)
        new = [r for r in findings if r[3] == 'short_continuation' and r not in existing]
        summary['new_short_continuation_pages'] = len(new)
        for row in new:
            print(f'New short continuation: {row[0]} {row[1]} page {row[2]}', file=sys.stderr)
    print(json.dumps(summary, indent=2))
    return bool(summary.get('new_short_continuation_pages'))

if __name__ == '__main__':
    sys.exit(main())
