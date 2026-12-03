#!/usr/bin/env python3
"""Flag reconciliation (static). usage: flag_reconcile.py REPO UPSTREAM_FLAGS_H REGISTRY.json OUT.csv
Lists every FLAG_* define in flags.h with value, whether upstream had it, setters/readers per file, registry status, and duplicate-value collisions."""
import csv, json, re, sys, collections
from pathlib import Path
repo, up, reg, out = Path(sys.argv[1]), Path(sys.argv[2]), json.load(open(sys.argv[3])), sys.argv[4]
def defs(p):
    d = {}
    for m in re.finditer(r'#define\s+(FLAG_\w+)\s+\(?\s*(0x[0-9a-fA-F]+|\d+)\s*\)?', Path(p).read_text()): d[m.group(1)] = int(m.group(2), 0)
    return d
dev = defs(repo / 'games/tbs/include/flags.h'); base = defs(up)
use = collections.defaultdict(lambda: {'set': set(), 'get': set()})
pat = re.compile(r'GameFlag_(Set|Clear|Get|Toggle)\w*\(\s*(FLAG_\w+)')
for f in (repo / 'games/tbs/src').rglob('*'):
    if f.suffix in ('.c', '.inc', '.h', '.s') and f.is_file():
        for m in pat.finditer(f.read_text(errors='replace')):
            use[m.group(2)]['get' if m.group(1) == 'Get' else 'set'].add(str(f.relative_to(repo)))
alloc = {int(k, 16) for k in reg.get('allocations', {})}; unn = {int(k, 16) for k in reg.get('existing_unnamed', {})}
byval = collections.defaultdict(list)
for n, v in dev.items(): byval[v].append(n)
LO, HI = 0xa0d, 0xee1; rows = []
for n, v in sorted(dev.items(), key=lambda x: x[1]):
    rows.append(dict(name=n, value=hex(v), in_ashfall_zone=LO <= v <= HI, new_vs_upstream=n not in base, value_changed=n in base and base[n] != v,
        in_registry_allocations=v in alloc, in_registry_unnamed=v in unn, same_value_as=';'.join(x for x in byval[v] if x != n), setters=len(use[n]['set']), readers=len(use[n]['get']),
        set_in=';'.join(sorted(use[n]['set']))[:300]))
with open(out, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
z = [r for r in rows if r['in_ashfall_zone']]; nw = [r for r in rows if r['new_vs_upstream']]
print('defines', len(dev), 'upstream', len(base), 'new', len(nw), 'changed value', sum(r['value_changed'] for r in rows))
print('in zone', len(z), 'in zone & in registry allocations', sum(r['in_registry_allocations'] for r in z), '; new flags outside zone', sum(1 for r in nw if not r['in_ashfall_zone']))
print('duplicate values (non-FLAG_IN_PARTY aliases):', sum(1 for r in rows if r['same_value_as']))
print('Ashfall-new/zone set but never read:', [r['name'] for r in nw if r['setters'] and not r['readers']][:15])
print('read but never set (new):', [r['name'] for r in nw if r['readers'] and not r['setters']][:15])
