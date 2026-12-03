#!/usr/bin/env python3
"""Central allocation check for Ashfall (static). ONE flag scanner: tools/ashfall_qa/flag_registry.py (numeric_evidence); this adds
registry-schema validation, message/music id checks and cross-branch named-vs-unnamed checks. Reservations cannot be bypassed:
the registry is looked up at tools/ashfall_qa/flag_registry.json (or --registry) and a missing/unreadable registry is an ERROR.
  alloc_manifest.py check <repo> [--registry R] [--others TREE ...] [--json OUT]
  alloc_manifest.py seed-existing <repo> [--registry R]   -> record current unnamed literal uses under "existing_unnamed" (review, then commit)
Registry schema (shared with flag_registry.py):
  {"allocations": {"0xa40": {"name": "FLAG_X", "owner": "GPT"}},            # future single-id reservations (flag_registry format)
   "ranges": [{"first": "0xa50", "last": "0xa5f", "owner": "Claude", "purpose": "..."}],    # future ranges
   "existing_unnamed": {"0x84d": {"sources": [...], "status": "vanilla|engine|ashfall", "note": ""}},   # legitimate EXISTING numeric uses (never reservations)
   "ownership_mappings": {"0xa77": {"name": "FLAG_NEW_NAME", "reviewed_by": "..."}}}              # reviewed: an existing numeric flag may be named
Missing input = ERROR (fail closed)."""
import argparse, collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'ashfall_qa'))
import flag_registry as fr
MUS = re.compile(r'^#define\s+((?:MUS|SE)_\w+)\s+(\d+)\b', re.M)
ENTRY = re.compile(r'(?:msgctxt "([^"]*)"\n)?msgid "([0-9]{5})"\nmsgstr ')
DEFAULT_REG = HERE.parent / 'ashfall_qa' / 'flag_registry.json'
ZA, ZB = fr.ALLOC_ZONE

def hx(v): return hex(v)
def ids_of(reg):
    """Expand every future reservation to (id, owner-label). Returns (ids, errors)."""
    e = []; seen = {}
    def take(i, label, legacy=False):
        if i in seen: e.append(f'reservation overlap at {hx(i)}: {seen[i]} and {label}')
        seen[i] = label
        if i > fr.FLAG_MAX or i < 0: e.append(f'reservation {hx(i)} ({label}) exceeds the 12-bit flag space')
        elif i in fr.RETIRED: e.append(f'reservation {hx(i)} ({label}) covers a retired flag')
        elif not (ZA <= i <= ZB) and not legacy: e.append(f'reservation {hx(i)} ({label}) is outside the allocation zone {hx(ZA)}-{hx(ZB)}')
    for k, v in reg.get('allocations', {}).items():
        try: take(int(k, 0), f"{v.get('name', '?')}/{v.get('owner', '?')}", fr.registered_legacy(int(k, 0), v))
        except ValueError: e.append(f'allocation key {k!r} is not a number')
    for r in reg.get('ranges', []) + reg.get('flags', []):      # 'flags' = legacy alias of 'ranges' (Pass 222 fixtures)
        try: a, b = int(r['first'], 0), int(r['last'], 0)
        except (KeyError, ValueError): e.append(f'bad range {r}'); continue
        if a > b: e.append(f'range {hx(a)}-{hx(b)} is reversed'); continue
        for i in range(a, min(b, fr.FLAG_MAX + 1) + 1): take(i, f"range {hx(a)}-{hx(b)}/{r.get('owner', '?')}")
        if b > fr.FLAG_MAX: e.append(f'range {hx(a)}-{hx(b)} exceeds 0xfff')
    return set(seen), e

def po_errors(path):
    t = Path(path).read_text(encoding='utf-8'); e = []
    ids = [m.group(2) for m in ENTRY.finditer(t)]
    dup = [i for i, n in collections.Counter(ids).items() if n > 1]
    if dup: e.append(f'duplicate message ids in raw catalogue entries: {dup[:5]}{"..." if len(dup) > 5 else ""}')     # BEFORE any dict conversion
    nums = sorted(int(i) for i in set(ids))
    if nums != list(range(len(nums))): e.append('message ids are not contiguous from 0 (skipped id)')
    return e, len(ids)

def check(repo, registry=None, others=()):
    repo = Path(repo); e = []; w = []; info = {}
    for rel in ('games/tbs/include/flags.h', 'games/tbs/include/songs.h', 'games/tbs/text/en.po'):
        if not (repo / rel).exists(): return [f'missing input {rel}'], w, info
    reg_path = Path(registry) if registry else (repo / 'tools/ashfall_qa/flag_registry.json')
    if not reg_path.exists(): return [f'reservation registry not found: {reg_path} (it cannot be omitted)'], w, info
    try: reg = json.loads(reg_path.read_text())
    except ValueError as x: return [f'reservation registry unreadable: {x}'], w, info
    s = fr.scan(repo, {'allocations': reg.get('allocations', {})})
    all_ids, re_ = ids_of(reg); e += re_
    registered_ids = {int(k, 0) for k, v in reg.get('allocations', {}).items() if v.get('state') == 'registered'}
    res_ids = all_ids - registered_ids
    for f in fr.check(repo, {'allocations': reg.get('allocations', {})}, ()):
        (e if f['severity'] == 'error' else w).append(f"{f['rule']}: {f['message']}")
    w = [x for x in w if not x.startswith('FLAG_BARE_ID_UNNAMED')]      # replaced by the recorded-existing check below
    named = {int(k, 0) for k in s['ids']}; existing = {int(k, 0) for k in reg.get('existing_unnamed', {})}
    for v in res_ids:
        if v in s['bare'] or v in named: e.append(f'reservation {hx(v)} collides with a flag already used in source')
    for v in all_ids:
        if v in existing: e.append(f'registry entry {hx(v)} overlaps a recorded existing unnamed use')
    unrec = [b for b in s['bare'] if b not in named and b not in existing]
    for b in unrec: (e if ZA <= b <= ZB else w).append(f'unnamed numeric flag {hx(b)} is in use but not recorded in existing_unnamed' + (' (inside the allocation zone: real collision risk)' if ZA <= b <= ZB else ' (run seed-existing and review)'))
    for b in existing - set(s['bare']):
        entry = reg['existing_unnamed'][hx(b)]
        mapping = reg.get('ownership_mappings', {}).get(hx(b), {})
        if entry.get('status') == 'named' and mapping.get('name') in s['ids'].get(hx(b), []) and mapping.get('reviewed_by'):
            continue
        w.append(f'existing_unnamed {hx(b)} is no longer referenced in source (stale record)')
    for o in others:
        op = Path(o)
        if not (op / 'games/tbs/include/flags.h').exists(): e.append(f'comparison tree missing or has no flags.h: {o}'); continue
        os_ = fr.scan(op); onamed = {int(k, 0): n for k, n in os_['ids'].items()}; maps = {int(k, 0) for k in reg.get('ownership_mappings', {})}
        for v in set(s['bare']) - named:       # used by number here, named there (or vice versa) => needs a reviewed mapping
            if v in onamed and v not in maps: e.append(f'cross-branch: {hx(v)} is an unnamed numeric use here but named {onamed[v]} in {o}; add a reviewed ownership_mappings entry')
        for v in set(os_['bare']) - set(onamed):
            if v in named and v not in maps: e.append(f'cross-branch: {hx(v)} is unnamed numeric in {o} but named {s["ids"][hx(v)]} here; add a reviewed ownership_mappings entry')
        for v in set(os_['bare']) - set(onamed):
            if v in res_ids: e.append(f'cross-branch: reservation {hx(v)} collides with a numeric use in {o}')
        for n, v in os_['flags'].items():
            if n in s['flags'] and s['flags'][n] != v: e.append(f'cross-branch: {n} is {hx(s["flags"][n])} here but {hx(v)} in {o}')
        for v, names in onamed.items():
            mine = s['ids'].get(hx(v))
            if mine and set(mine).isdisjoint(names) and not any(re.search(r'_(FIRST|LAST)$|_(00|FF)$', n) for n in names + mine) and v not in fr.ALIASES_ALLOWED:
                e.append(f'cross-branch: {hx(v)} named {mine} here but {names} in {o}')
    m = fr.MUSIC if hasattr(fr, 'MUSIC') else None
    mus = collections.Counter(v for _, v in MUS.findall((repo / 'games/tbs/include/songs.h').read_text(errors='replace')))
    d = [k for k, n in mus.items() if n > 1]
    if d: e.append(f'duplicate music/SE ids: {d}')
    pe, n = po_errors(repo / 'games/tbs/text/en.po'); e += pe
    info = dict(named_flags=len(s['flags']), unnamed_literals=len(set(s['bare']) - named), recorded_existing=len(existing), reservations=len(res_ids), registered=len(registered_ids), messages=n, music_ids=len(mus))
    return e, w, info

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=('check', 'seed-existing')); ap.add_argument('repo'); ap.add_argument('--registry', '--reservations'); ap.add_argument('--others', nargs='*', default=[]); ap.add_argument('--json'); a = ap.parse_args()
    if a.cmd == 'seed-existing':
        p = Path(a.registry) if a.registry else DEFAULT_REG; reg = json.loads(p.read_text()) if p.exists() else {'allocations': {}}
        ev = fr.numeric_evidence(a.repo); named = set(fr.scan(a.repo)['flags'].values())
        reg.setdefault('existing_unnamed', {})
        for v, src in ev.items():
            if v not in named: reg['existing_unnamed'].setdefault(hx(v), dict(sources=sorted({s[0] for s in src}), status='unreviewed', note=''))
        p.write_text(json.dumps(reg, indent=1, sort_keys=True)); print('recorded', len(reg['existing_unnamed']), 'existing unnamed uses in', p); return 0
    e, w, info = check(a.repo, a.registry, a.others)
    for x in w: print('WARN ', x)
    for x in e: print('ERROR', x)
    print(json.dumps(info)); print(f'allocation check: {len(e)} errors, {len(w)} warnings')
    if a.json: Path(a.json).write_text(json.dumps(dict(errors=e, warnings=w, info=info), indent=1))
    return 1 if e else 0
if __name__ == '__main__': sys.exit(main())
