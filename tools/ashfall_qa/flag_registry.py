"""Persistent-flag allocator and registry (Priority 4).

Source facts (games/tbs/include/game/game_flags.h): a flag number is 12 bits; GAME_FLAG_BYTE shifts the number
up 20 and back down 23, so 4096 and above WRAP onto lower flags.  Ranges below are from flags.h comments.
Ranges marked assumed=True are NOT proven by source and are kept out of automatic allocation.

Usage:
  flag_registry.py scan   TREE            -> gap analysis + JSON registry
  flag_registry.py check  TREE [--registry flag_registry.json] [--others TREE ...]
  flag_registry.py alloc  TREE NAME [--count N] [--owner X] [--registry R] [--write]
Exit 1 on any error finding.  Never edits flags.h; --write only updates the registry JSON.
"""
from __future__ import annotations
import argparse, json, re, sys
from pathlib import Path

FLAG_BITS = 12
FLAG_MAX = (1 << FLAG_BITS) - 1
# (first, last, kind, allocatable, assumed, note)
RANGES = [
    (0x000, 0x01f, 'party',       False, False, 'FLAG_IN_PARTY(character) = character id'),
    (0x020, 0x0ff, 'engine',      False, False, 'childhood/djinn (48+), djinn hiding (128+) and early story flags'),
    (0x100, 0x1ff, 'system',      False, False, 'FLAG_SYSTEM_FIRST..LAST: runtime/system flags (area visited at 0x180+)'),
    (0x200, 0x2ff, 'scene_temp',  False, False, 'reset on scene change (FLAG_SCENE_TEMP_*)'),
    (0x300, 0x3ff, 'area_temp',   False, False, 'reset on area change (FLAG_AREA_TEMP_*); 0x3f0 and 0x3f8 are live inside it'),
    (0x400, 0x7ff, 'engine_misc', False, True,  'shop stock rows from 0x400; extent unverified, so treated as reserved'),
    (0x800, 0xfff, 'persistent',  True,  False, 'story/treasure flags; 0xfa0.. are treasure-style flags in vanilla'),
]
# flags.h L2698-2701: 0xa00-0xa0c are the dark-story block; 0xa03/0xa06/0xa08/0xa09 are retired and must stay unused;
# vanilla range holes must never be reused (flags are addressed as base + scene offset).
ASHFALL_RESERVED = [(0xa00, 0xa0c, 'dark-story block (flags.h comment)')]
RETIRED = {0xa03, 0xa06, 0xa08, 0xa09}
# Allocation zone: only above the dark-story block and below the vanilla treasure flags (first vanilla id there is 0xee2+).
ALLOC_ZONE = (0xa0d, 0xee1)
# Exact historical assignments in dev/pass-214 at 31db393858. These are
# occupied save bits, not additional allocation ranges. Never grant an
# out-of-zone reservation based only on a registry-supplied name.
LEGACY_REGISTERED = {
    0x884: "FLAG_DARK_WATCHER_SANCTUM_CORRIDOR",
    0x885: "FLAG_DARK_WATCHER_VAULT",
    0x886: "FLAG_DARK_WATCHER_SANCTUM_STATUE",
    0x888: "FLAG_DARK_MENARDI_DUEL_DONE",
    0x889: "FLAG_DARK_MIA_SOLO",
    0x88a: "FLAG_DARK_MIA_THIEVES_DONE",
    0x88b: "FLAG_DARK_MIA_THIEVES_ACTIVE",
    0x88d: "FLAG_DARK_ASH_JENNA_TOLBI",
    0x8b6: "FLAG_DARK_KEGARE_FOUGHT",
    0x8b7: "FLAG_DARK_KEGARE_BEATEN",
    0x8ea: "FLAG_DARK_KEGARE_PENDING",
    0x8e9: "FLAG_DARK_KEGARE_WON",
    0x8b8: "FLAG_DARK_ASH_JENNA_LAMAKAN_HERE",
    0x8b9: "FLAG_DARK_ASH_JENNA_LAMAKAN_MET",
    0xa00: "FLAG_DARK_HEART_FOUGHT",
    0xa01: "FLAG_DARK_HEART_BEATEN",
    0xa02: "FLAG_DARK_HEART_SPEAKING",
    0xa04: "FLAG_DARK_MANTICORE_RETURN_SEEN",
    0xa05: "FLAG_DARK_MIA_REUNITED",
    0xa07: "FLAG_DARK_FINALE_DONE",
    0xa0a: "FLAG_DARK_ASH_JENNA_LALIVERO",
    0x8e1: "FLAG_DARK_ASH_VALE_FOUGHT",
    0x8e2: "FLAG_DARK_ASH_GATE_FOUGHT",
    0x8e3: "FLAG_DARK_ASH_VALE_PENDING",
    0x8e0: "FLAG_DARK_ASH_JENNA_SPEAKING",
    0x8e4: "FLAG_DARK_ASH_GATE_PENDING",
    0x8e5: "FLAG_DARK_SARAH_FOUGHT",
    0x8e6: "FLAG_DARK_SARAH_PENDING",
    0x8e7: "FLAG_DARK_SARAH_SPEAKING",
    0x8e8: "FLAG_DARK_SARAH_STAGE_BIT0",
    0x8eb: "FLAG_DARK_SARAH_STAGE_BIT1",
    0x8ec: "FLAG_DARK_SARAH_VAULT_FOUGHT",
    0x8ed: "FLAG_DARK_SARAH_TOLBI_FOUGHT",
    0x8ee: "FLAG_DARK_SARAH_LALIVERO_FOUGHT",
    0xa0b: "FLAG_DARK_MYSTERY_PENDING",
    0x8db: "FLAG_DARK_MYSTERY_DONE",
    0xa0c: "FLAG_DARK_RIFT_FOUGHT",
    0x8dc: "FLAG_DARK_RIFT_BEATEN",
    0x8dd: "FLAG_DARK_RIFT_SEAL_LIT",
    0x8de: "FLAG_DARK_RIFT_PAIR_FOUNTAIN",
    0x8df: "FLAG_DARK_RIFT_PAIR_MAZE",
    0x8f1: "FLAG_DARK_RIFT_PAIR_MEMORY",
    0x8ef: "FLAG_DARK_RIFT_SHORTCUT_OPEN",
    0x8f2: "FLAG_DARK_RIFT_ANCHOR_SEALED",
    0x8f3: "FLAG_DARK_RIFT_CAUSEWAY_SEEN",
    0x8f4: "FLAG_DARK_RIFT_GATE_SEEN",
    0x8f5: "FLAG_DARK_RIFT_BEACON_SEEN",
    0x8f6: "FLAG_DARK_RIFT_BEACON_CROSSED",
    0x8f8: "FLAG_DARK_RIFT_RITUAL_SEEN",
    0x8f9: "FLAG_CHEST_UMBRAL_RITUAL",
    0x918: "FLAG_DARK_RIFT_KARIS_FOUGHT",
    0x919: "FLAG_DARK_RIFT_KARIS_BEATEN",
    0x91a: "FLAG_DARK_WRAITH_SPEAKING",
    0x91b: "FLAG_DARK_ATROPOS_PENDING",
    0x91c: "FLAG_DARK_ATROPOS_BEATEN",
}

def registered_legacy(rid, entry):
    return entry.get('state') == 'registered' and LEGACY_REGISTERED.get(rid) == entry.get('name') and rid in LEGACY_REGISTERED
ALIASES_ALLOWED = {0x3f0, 0x3f8}  # defined by name inside area-temp; known, documented
DEF = re.compile(r'^#define\s+(FLAG_\w+)(\([^)]*\))?\s+\(?\s*(0x[0-9a-fA-F]+|\d+)\b', re.M)


def parse(tree) -> dict:
    p = Path(tree) / 'games/tbs/include/flags.h'
    out = {}
    for m in DEF.finditer(p.read_text(errors='ignore')):
        if m[2]:  # parameterised macro: a base, not a single flag
            continue
        out.setdefault(m[1], int(m[3], 0))
    return out


def kind_of(n: int):
    for a, b, k, alloc, assumed, note in RANGES:
        if a <= n <= b:
            return k, alloc, assumed
    return 'out_of_range', False, False


# Native ActorTemplate.condition and Trigger.condition are either a clear
# flag number or CONDITION_FLAG_SET (0x1000) ORed with a flag number.
# Inspect only the condition column, never coordinates, item IDs or message IDs.
LITERAL = r"(?:0x[0-9a-fA-F]+|[0-9]+)"
FLAG_CALL = re.compile(r"(?:GameFlag|Flag|FieldGameFlag)_\w+\(\s*(" + LITERAL + r")\s*[,)]")
FLAG_SET = re.compile(r"\bIF_FLAG_SET\(\s*(" + LITERAL + r")\s*\)")
TABLE = re.compile(r"\bstruct\s+(Trigger|ActorTemplate)\s+(\w+)\s*\[\s*\]\s*=\s*\{(.*?)\n\s*\};", re.S)


def condition_id(expr):
    """Recognize literal conditions. Do not claim symbolic arithmetic coverage."""
    m = re.fullmatch(LITERAL, expr.strip())
    if m:
        value = int(m[0], 0)
        return value & FLAG_MAX if 0x1000 <= value < 0x2000 else value
    m = FLAG_SET.fullmatch(expr.strip())
    return int(m[1], 0) if m else None


def split_row(row):
    parts, start, depth = [], 0, 0
    for i, ch in enumerate(row):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        elif ch == ',' and depth == 0:
            parts.append(row[start:i].strip()); start = i + 1
    parts.append(row[start:].strip())
    return parts


def numeric_evidence(tree):
    """Literal C/header/include flag calls and scene-table conditions.

    Assembly, symbolic arithmetic, and external reservations still need review.
    Strip comments and strings so examples are not mistaken for live references.
    """
    found = {}
    def add(value, path, kind):
        found.setdefault(value, set()).add((str(path), kind))
    root = Path(tree)
    for p in (root / 'games/tbs/src').rglob('*'):
        if not p.is_file() or p.suffix not in ('.c', '.h', '.inc'):
            continue
        t = p.read_text(errors='ignore')
        t = re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"', '', t, flags=re.S)
        rel = p.relative_to(root)
        for m in FLAG_CALL.finditer(t):
            # IsConditionActive consumes an encoded condition, not a raw id.
            call = m[0].split('(', 1)[0]
            value = condition_id(m[1]) if call.endswith('_IsConditionActive') else int(m[1], 0)
            add(value, rel, 'call')
        for m in FLAG_SET.finditer(t):
            add(int(m[1], 0), rel, 'IF_FLAG_SET')
        for m in TABLE.finditer(t):
            index = 2 if m[1] == 'Trigger' else 1
            # Individual initializer rows also work in mutually exclusive #if
            # branches, without assuming that their braces coexist at runtime.
            for row in re.findall(r'\{([^{}]*)\}', m[3]):
                parts = split_row(row)
                if len(parts) <= index:
                    continue
                value = condition_id(parts[index])
                if value is not None:
                    add(value, rel, m[1] + '.condition')
    return {n: sorted(v) for n, v in sorted(found.items())}


def numeric_uses(tree) -> set[int]:
    return set(numeric_evidence(tree))


def scan(tree, registry: dict | None = None) -> dict:
    flags = parse(tree)
    bare = numeric_uses(tree)
    by_id: dict[int, list[str]] = {}
    for n, v in flags.items():
        by_id.setdefault(v, []).append(n)
    reg_ids = {int(k, 0): v for k, v in (registry or {}).get('allocations', {}).items()}
    used = set(by_id) | bare | set(reg_ids)
    free = []
    for a, b, k, alloc, assumed, _ in RANGES:
        if not alloc:
            continue
        reserved = set()
        for ra, rb, _n in ASHFALL_RESERVED:
            reserved |= set(range(ra, rb + 1))
        run = []
        for i in range(a, b + 1):
            if i in used or i in reserved:
                if run: free.append((run[0], run[-1])); run = []
            else:
                run.append(i)
        if run: free.append((run[0], run[-1]))
    return dict(flags=flags, ids={hex(k): v for k, v in sorted(by_id.items())}, bare=sorted(bare), free_runs=free, registry_ids=reg_ids)


def check(tree, registry=None, others=()) -> list[dict]:
    s = scan(tree, registry)
    fs = []
    def F(rule, sev, msg, **kw): fs.append(dict(rule=rule, severity=sev, message=msg, **kw))
    for n, v in s['flags'].items():
        k, alloc, assumed = kind_of(v)
        if v > FLAG_MAX:
            F('FLAG_WRAPS', 'error', f'{n}={v:#x} exceeds 12 bits and wraps onto {v & FLAG_MAX:#x}', symbol=n)
        elif k == 'out_of_range':
            F('FLAG_OUT_OF_RANGE', 'error', f'{n}={v:#x}', symbol=n)
    for v, names in ((int(k, 0), n) for k, n in s['ids'].items()):
        names = [x for x in names if not re.search(r'_(FIRST|LAST)$|_(00|FF)$', x)]   # range bounds alias their members
        if len(names) > 1 and v not in ALIASES_ALLOWED:
            F('FLAG_DUPLICATE_ID', 'error', f'{v:#x} is defined by {names}', ids=names)
    for ra, rb, why in ASHFALL_RESERVED:
        pass
    for n, v in s['flags'].items():
        if v in RETIRED:
            F('FLAG_RETIRED_SLOT_USED', 'error', f'{n} uses retired slot {v:#x}, which must stay unused', symbol=n)
    for b in s['bare']:
        if b > FLAG_MAX:
            F('FLAG_BARE_WRAPS', 'error', f'bare flag {b:#x} exceeds 12 bits', id=b)
        elif b in RETIRED:
            F('FLAG_RETIRED_BARE_USED', 'error', f'bare flag {b:#x} uses a retired slot', id=b)
        elif hex(b) not in s['ids'] and kind_of(b)[1]:
            F('FLAG_BARE_ID_UNNAMED', 'warning', f'{b:#x} is used by number in source but has no name in flags.h; it is not free', id=b)
    persist_new = [v for v in s['flags'].values() if kind_of(v)[0] in ('scene_temp', 'area_temp')]
    for rid, owner in s['registry_ids'].items():
        names = s['ids'].get(hex(rid), [])
        state = owner.get('state', 'reserved')
        if state not in ('reserved', 'registered'):
            F('REGISTRY_BAD_STATE', 'error', f'invalid allocation state at {rid:#x}: {state}')
        if rid in RETIRED or not 0 <= rid <= FLAG_MAX:
            F('REGISTRY_INVALID_ID', 'error', f'registry entry {rid:#x} is retired or outside 12 bits')
        if not (ALLOC_ZONE[0] <= rid <= ALLOC_ZONE[1]) and not registered_legacy(rid, owner):
            F('REGISTRY_ID_OUTSIDE_ZONE', 'error', f'registry entry {rid:#x} is outside the allocation zone')
        if state == 'registered':
            if not owner.get('owner') or names != [owner.get('name')]:
                F('REGISTRY_REGISTERED_MISMATCH', 'error', f'registered {rid:#x} must have an owner and exact source name: {names}')
        else:
            if rid in s['bare']:
                F('REGISTRY_BARE_ID_TAKEN', 'error', f'registry reservation {rid:#x} overlaps a literal flag use')
            if names:
                F('REGISTRY_ID_TAKEN', 'error', f'registry reservation {rid:#x} overlaps source names {names}')
    for o in others:                                   # cross-branch
        os_ = scan(o)
        for hx, names in os_['ids'].items():
            mine = s['ids'].get(hx)
            if mine and set(mine).isdisjoint(names):
                F('CROSS_BRANCH_FLAG_COLLISION', 'error', f'{hx}: {mine} here vs {names} in {o}')
        for n, v in os_['flags'].items():
            if n in s['flags'] and s['flags'][n] != v:
                F('CROSS_BRANCH_FLAG_MOVED', 'error', f'{n}: {s["flags"][n]:#x} here vs {v:#x} in {o}')
    return fs


def allocate(tree, name, count=1, owner='', registry=None, others=()):
    if count < 1:
        raise ValueError('allocation count must be positive')
    s = scan(tree, registry)
    taken = set(s['registry_ids'])
    for o in others:
        os_ = scan(o); taken |= {int(k, 0) for k in os_['ids']} | set(os_['bare'])
    za, zb = ALLOC_ZONE
    for a, b in s['free_runs']:
        a, b = max(a, za), min(b, zb)
        for start in range(a, b - count + 2):
            span = range(start, start + count)
            if all(i not in taken for i in span):
                return list(span)
    raise RuntimeError('no free persistent flags')


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=('scan', 'check', 'alloc')); ap.add_argument('tree')
    ap.add_argument('name', nargs='?'); ap.add_argument('--count', type=int, default=1); ap.add_argument('--owner', default='')
    ap.add_argument('--registry'); ap.add_argument('--others', nargs='*', default=[]); ap.add_argument('--write', action='store_true')
    a = ap.parse_args(argv)
    registry_path = Path(a.registry) if a.registry else Path(a.tree) / 'tools/ashfall_qa/flag_registry.json'
    if not registry_path.is_file():
        ap.error(f'missing registry: {registry_path}')
    reg = json.loads(registry_path.read_text())
    if a.cmd == 'scan':
        s = scan(a.tree, reg); tot = sum(b - x + 1 for x, b in s['free_runs'])
        za, zb = ALLOC_ZONE
        safe = sum(max(0, min(b, zb) - max(x, za) + 1) for x, b in s['free_runs'])
        print(json.dumps(dict(named=len(s['flags']), bare_numeric=len(s['bare']), vanilla_holes_do_not_use=tot - safe, safe_to_allocate=safe, coverage='literal static candidates only; review symbolic, assembly and detached reservations before allocation', zone=[hex(za), hex(zb)]), indent=1)); return 0
    if a.cmd == 'check':
        fs = check(a.tree, reg, a.others)
        for f in fs: print(f['severity'].upper(), f['rule'], f['message'])
        return 1 if any(f['severity'] == 'error' for f in fs) else 0
    if not a.name: ap.error('alloc needs NAME')
    if not re.fullmatch(r'FLAG_[A-Z0-9_]+', a.name): ap.error('NAME must look like FLAG_X')
    if a.name in parse(a.tree) or any(v.get('name') == a.name for v in reg['allocations'].values()):
        print('REJECT: name already exists'); return 1
    ids = allocate(a.tree, a.name, a.count, a.owner, reg, a.others)
    for i, n in enumerate(ids):
        print(f'#define {a.name}{"" if a.count == 1 else f"_{i}"} {n:#x}')
        reg['allocations'][hex(n)] = dict(name=a.name + ('' if a.count == 1 else f'_{i}'), owner=a.owner)
    if a.write and a.registry:
        Path(a.registry).write_text(json.dumps(reg, indent=1, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
