#!/usr/bin/env python3
"""Inventory references to registered Ashfall save flags.

Static lexical evidence, NOT a reachability or dead-code proof.
Distinguishes reads, sets, clears, toggles and non-direct references in
C, headers, assembler and include tables. The latter may be condition
consumers, config/argument setters, symbolic aliases or unrelated uses.
Computed numeric ranges, aliases and runtime ownership require review.
No flag is changed or made available by this report.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

# Keep newlines to preserve source line numbers. Ignore strings and comments.
IGNORED = re.compile(
    r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|'
    r"'(?:\\.|[^'\\])*'"
)
TOKEN = re.compile(r'\bFLAG_\w+\b')
DIRECT = re.compile(
    r'\bGameFlag_(Set|Get|Clear|Toggle)(?:Far)?\s*'
    r'\(\s*(FLAG_\w+)\s*\)'
)
KIND = {'Set': 'set', 'Get': 'read', 'Clear': 'clear', 'Toggle': 'toggle'}


def mask_ignored(source):
    return IGNORED.sub(lambda m: re.sub(r'[^\n]', ' ', m[0]), source)


def audit(root):
    root = Path(root)
    registry = json.loads((root / 'tools/ashfall_qa/flag_registry.json').read_text())
    flags = {v['name']: {'value': k, 'references': []}
             for k, v in registry['allocations'].items()}
    if not flags or len(flags) != len(registry['allocations']):
        raise ValueError('Empty registry or duplicate flag names')
    for base in ('games/tbs/src', 'games/tbs/include'):
        folder = root / base
        if not folder.is_dir():
            raise ValueError(f'Missing source directory: {base}')
        for path in sorted(folder.rglob('*')):
            if path.suffix not in ('.c', '.h', '.inc', '.s', '.S') or not path.is_file():
                continue
            original = path.read_text(errors='replace')
            masked = mask_ignored(original)
            # Ignore flag definitions' own names, but retain other tokens on
            # the same line (aliases, computed expressions and macro bodies).
            declarations = {m.start(1) for m in re.finditer(
                r'(?m)^[ \t]*#[ \t]*define[ \t]+(FLAG_\w+)\b', masked)}
            direct = {m.start(2): KIND[m[1]] for m in DIRECT.finditer(masked)}
            lines = original.splitlines()
            rel = path.relative_to(root).as_posix()
            for m in TOKEN.finditer(masked):
                if m[0] not in flags or m.start() in declarations:
                    continue
                line = masked.count('\n', 0, m.start()) + 1
                flags[m[0]]['references'].append({
                    'kind': direct.get(m.start(), 'other'),
                    'file': rel,
                    'line': line,
                    'source': lines[line - 1].strip()[:240]
                })
    for f in flags.values():
        f['counts'] = dict(Counter(r['kind'] for r in f['references']))
        counts = f['counts']
        # Clears alone are NOT evidence that a bit can become set.
        if not f['references']:
            f['classification'] = 'no_symbolic_reference_found'
        elif counts.get('read') and not (counts.get('set') or counts.get('toggle')):
            f['classification'] = 'read_without_direct_set_or_toggle'
        elif counts.get('set') and not (counts.get('read') or counts.get('toggle')):
            f['classification'] = 'set_without_direct_read_or_toggle'
        elif not (counts.get('read') or counts.get('set') or counts.get('toggle')):
            f['classification'] = 'other_or_clear_only'
        else:
            f['classification'] = 'direct_access_found'
    return flags


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('root')
    ap.add_argument('--json', type=Path)
    args = ap.parse_args()
    flags = audit(args.root)
    print('Registered flags:', len(flags))
    print('Classifications:', dict(Counter(f['classification'] for f in flags.values())))
    for name, f in flags.items():
        if f['classification'] == 'direct_access_found':
            continue
        print(name, f['value'], f['classification'], f['counts'])
        for r in f['references'][:12]:
            print(f"  {r['kind']}: {r['file']}:{r['line']} {r['source']}")
        if len(f['references']) > 12:
            print(f"  ... {len(f['references']) - 12} more (full report in JSON)")
    if args.json:
        args.json.write_text(json.dumps(flags, indent=2) + '\n')
    print('Evidence: static lexical inventory; no flags retired, no reachability claim.')


if __name__ == '__main__':
    main()
