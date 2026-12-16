"""Read-only catalogue presentation inventory. Findings are not proof of clipping.
Plain prose with standard end controls is measured; special controls and
non-dialogue entries require separate context-specific review. No auto-rewrite.
"""
import argparse
import collections
import json
from pathlib import Path
import re
import textbox


def audit(po, widths, policy):
    summary = collections.Counter()
    rules = collections.Counter()
    findings = []
    for ctx, mid, raw in textbox.entries(po):
        summary['catalogue_entries'] += 1
        if not re.search(r'\{end_(?:wait|now|keep)\}$', raw):
            summary['other_or_nonstandard_end'] += 1
            continue
        if '{' in textbox.PLAIN_CONTROLS.sub('', raw) or '}' in textbox.PLAIN_CONTROLS.sub('', raw):
            summary['special_control_review'] += 1
            continue
        summary['plain_messages_measured'] += 1
        r = textbox.analyse(ctx, mid, raw, widths, 27, 3, 27 * widths[ord('0')], policy)
        summary['plain_pages_measured'] += len(r['pages'])
        if r['findings']:
            summary['plain_messages_flagged'] += 1
            if any(f['rule'] not in textbox.STYLE_REVIEW for f in r['findings']):
                summary['plain_messages_with_policy_limit_findings'] += 1
            rules.update(f['rule'] for f in r['findings'])
            findings.append(r)
    return {'summary': dict(summary), 'rules': dict(rules), 'spacing_policy': policy, 'findings': findings}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', default=None)
    p.add_argument('--po', default=None)
    p.add_argument('--spacing-policy', choices=['legacy', 'capped'], default='capped')
    p.add_argument('--json', required=True)
    a = p.parse_args()
    root = textbox.core._find_root(a.root)
    widths, _ = textbox.font(root)
    r = audit(Path(a.po or root/'games/tbs/text/en.po').read_text(encoding='utf-8'), widths, a.spacing_policy)
    Path(a.json).write_text(json.dumps(r, indent=1))
    print(json.dumps({k:v for k,v in r.items() if k != 'findings'}, indent=2))

if __name__ == '__main__':
    main()
