#!/usr/bin/env python3
"""Battleforge: encounters, formations and enemy stats for Ashfall, read from and written as the game's own C.

    python3 battleforge.py inventory                 enemies, formations, zones (counts, Ashfall rows)
    python3 battleforge.py allocate                  formation ids and enemy rows in use, against the agreed ranges
    python3 battleforge.py curve                     the native stat-by-level curve (vanilla rows only)
    python3 battleforge.py propose BASE LEVEL [--role regular|elite|boss] [--name NAME] [--row N]
                                                     a new enemy row scaled from a native one, as C to review
    python3 battleforge.py formation ID MEMBERS...   a formation entry as C (MEMBER = row[:min[:max]])
    python3 battleforge.py estimate ROW --party FIXTURE.json|LEVEL
                                                     a rough fight estimate against a party fixture, or the recorded
                                                     party nearest that level (parties.json)
    python3 battleforge.py levels ROW[xCOUNT]|fID ... the same fight (fID: a formation) against every recorded party, level 8 to 35
    python3 battleforge.py align [--formation ID] [--preview OUT.png [--order IDS]] [--strict]
                                                     enemy ground alignment: feet against the battle spot per
                                                     class, pose landings, back frames, formation spread

Battleforge never edits games/: every output is a C snippet or JSON for a person to review and place. Balance
numbers here are a first estimate from the native curve and Golden Sun's damage formula; a fight is accepted only
after GPT's combat simulator (calibrated against mGBA) and a native battle run. Read docs/forges-handoff.md.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

import allocation_registry as registry
import combat_math

ROOT = Path(__file__).resolve().parents[3]
TBS = ROOT / 'games' / 'tbs'
ENEMIES = TBS / 'src' / 'game' / 'enemies.c'
FORMATIONS = TBS / 'src' / 'battle' / 'formations.c'
ZONES = TBS / 'src' / 'overworld' / 'encounter_zones.c'
HEADERS = [TBS / 'include' / 'enemy_ids.h', TBS / 'include' / 'heart_campaign.h']

VANILLA_ROWS = 164          # rows 0..163 are The Broken Seal's own enemies (enemy_ids.h, ENEMY_ROW_MYSTERY_LEADER)
VANILLA_FORMATIONS = 380    # formations 0..379 are the base game's (battle_formation.h)
SLOTS = 6                   # sprite slots a battle holds (battle_formation.h)

# Agreed allocation (docs/ashfall-tool-assignments.md, 2026-12-06). Formation ids by use; flags by developer.
FORMATION_CLAIMS = {402: 'Tret root defense', 406: 'Hollow Roots', 407: 'Hollow Roots', 408: 'Hollow Roots',
                    409: 'Buried Observatory', 410: 'Forbidden Sanctum',
                    412: 'Mercury Cuttle group', 413: 'Mercury Spirit group',
                    414: 'Venus ward group', 415: 'Venus golem group',
                    416: 'Tret branch infestation', 417: 'Fuchin spirit group'}
FLAG_RANGES = {'GPT': (0xb13, 0xcff), 'Claude': (0xd00, 0xebf)}     # enemy rows and formations: allocation_registry.py

STATS = ('hp', 'pp', 'atk', 'def', 'agi')
ROLE = {   # multipliers on the curve for a new row, and actions a round
    'regular': dict(hp=1.0, atk=1.0, def_=1.0, turns=1),
    'elite': dict(hp=2.5, atk=1.1, def_=1.1, turns=1),
    'boss': dict(hp=8.0, atk=1.15, def_=1.2, turns=2),
}


# --------------------------------------------------------------------------- C reading

def _strip_comments(text):
    """Comments out, but each `// ...` line kept as a marker the entry splitter can attach to the next entry."""
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    return text


def _defines(tbs=TBS):
    out = {}
    for h in [tbs / 'include' / 'enemy_ids.h', tbs / 'include' / 'heart_campaign.h']:
        for m in re.finditer(r'^\s*#define\s+([A-Z_][A-Z0-9_]*)\s+(\d+|0x[0-9a-fA-F]+)\s*$', h.read_text(), re.M):
            out[m.group(1)] = int(m.group(2), 0)
    for m in re.finditer(r'^\s*([A-Z_][A-Z0-9_]*)\s*=\s*(\d+)\s*,', (tbs / 'include' / 'enemy_ids.h').read_text(), re.M):
        out.setdefault(m.group(1), int(m.group(2)))
    return out


def _value(tok, defs):
    tok = tok.strip()
    if re.fullmatch(r'-?\d+|0x[0-9a-fA-F]+', tok):
        return int(tok, 0)
    if tok in defs:
        return defs[tok]
    m = re.fullmatch(r'([A-Z_][A-Z0-9_]*)\s*([+-])\s*(\d+)', tok)
    if m and m.group(1) in defs:
        return defs[m.group(1)] + (1 if m.group(2) == '+' else -1) * int(m.group(3))
    return tok                                  # a symbol Battleforge does not resolve (ability, item, strategy)


def parse_array(path, name, defs=None):
    """The entries of a `const struct X name[] = { {...}, ... };` initializer, by id: plain entries follow the
    one before, `[id] =` entries sit at their id, and ids nobody initializes come back empty with 'hole': True. Each entry: {'fields': {field: value or [values]}, 'comment': the // lines just above it, 'line'}."""
    defs = _defines() if defs is None else defs
    text = Path(path).read_text()
    start = re.search(re.escape(name) + r'\[\]\s*=\s*\{', text)
    if not start:
        raise ValueError(f'{path}: {name} not found')
    i, depth, by_id, next_id, gap_start = start.end(), 1, {}, 0, start.end()
    comment, entry_start = [], None
    line_of = lambda k: text.count('\n', 0, k) + 1  # noqa: E731
    while depth and i < len(text):
        if text.startswith('//', i):
            j = text.index('\n', i)
            if depth == 1:
                comment.append(text[i + 2:j].strip())
            i = j + 1
            continue
        if text.startswith('/*', i):
            i = text.index('*/', i) + 2
            continue
        ch = text[i]
        if ch == '{':
            depth += 1
            if depth == 2:
                entry_start = i
        elif ch == '}':
            depth -= 1
            if depth == 1:
                body = _strip_comments(re.sub(r'//[^\n]*', '', text[entry_start + 1:i]))
                head = _strip_comments(re.sub(r'//[^\n]*', '', text[gap_start:entry_start]))
                at, row = _entry_id(head, defs, next_id, f'{Path(path).name}:{line_of(entry_start)}'), None
                if at in by_id:
                    raise ValueError(f'{Path(path).name}:{line_of(entry_start)}: {name}[{at}] is defined twice (also line {by_id[at]["line"]})')
                row = dict(fields=_fields(body, defs), comment=' '.join(comment), line=line_of(entry_start))
                by_id[at] = row; next_id = at + 1; gap_start = i + 1
                comment = []
        i += 1
    # C zero-fills the ids nobody initializes: keep them in the list, marked, so an entry's index is always its id.
    return [by_id.get(k) or dict(fields={}, comment='', line=None, hole=True) for k in range(max(by_id, default=-1) + 1)]


def _entry_id(head, defs, following, where):
    """The id of an entry from the text before its brace: `[421] =`, `[FORMATION_X] =`, or the one after the last."""
    m = re.fullmatch(r'[\s,]*(?:\[([^\]]*)\]\s*=)?\s*', head)
    if not m:
        raise ValueError(f'{where}: cannot read {head.strip()!r} before this entry')
    if m.group(1) is None:
        return following
    v = _value(m.group(1), defs)
    if type(v) is not int or v < 0:
        raise ValueError(f'{where}: designator [{m.group(1)}] is not a known id')
    return v


def _fields(body, defs):
    fields = {}
    if re.fullmatch(r'\s*0?\s*', body):
        return fields
    for m in re.finditer(r'\.(\w+)\s*=\s*(\{[^}]*\}|"[^"]*"|[^,]+)', body):
        k, v = m.group(1), m.group(2).strip()
        if v.startswith('{'):
            fields[k] = [_value(t, defs) for t in v[1:-1].split(',') if t.strip()]
        elif v.startswith('"'):
            fields[k] = v[1:-1]
        else:
            fields[k] = _value(v, defs)
    return fields


def load():
    enemies = parse_array(ENEMIES, 'gEnemy_Definitions')
    # enemies.c ends with a sentinel row (name "\xff" only): a new row goes before it, never after.
    if enemies and set(enemies[-1]['fields']) == {'name'} and enemies[-1]['fields']['name'].lower() == '\\xff':
        enemies = enemies[:-1]
    formations = parse_array(FORMATIONS, 'gFormations')
    zones = parse_array(ZONES, 'gEncounterZones')
    return dict(enemies=enemies, formations=formations, zones=zones, defines=_defines())


def enemy_names(defs=None):
    """Row -> name from enum EnemyId (ids are row + ENEMY_ID_FIRST) and ENEMY_ROW_* defines."""
    defs = defs or _defines()
    first = defs.get('ENEMY_ID_FIRST', 8)
    out = {}
    for k, v in defs.items():
        if k.startswith('ENEMY_ROW_') and k != 'ENEMY_ROW_LAST':
            out.setdefault(v, k[len('ENEMY_ROW_'):].lower())
        elif k.startswith('ENEMY_') and not k.startswith(('ENEMY_ID_', 'ENEMY_ROW_')):
            out.setdefault(v - first, k[len('ENEMY_'):].lower())
    return out


# --------------------------------------------------------------------------- analysis

def allocation(data=None):
    data = data or load()
    used = {}
    for fid, f in enumerate(data['formations']):
        if fid >= VANILLA_FORMATIONS and f['fields']:
            used[fid] = f['comment'][:80]
    rows = {r: e['comment'][:80] for r, e in enumerate(data['enemies']) if r >= VANILLA_ROWS}
    declared = {k: v for k, v in data['defines'].items() if k.startswith('FORMATION_')}
    problems = []
    for name, fid in declared.items():
        if fid >= len(data['formations']):
            problems.append(f'{name} = {fid} has no entry in formations.c ({len(data["formations"])} entries)')
    for fid, use in FORMATION_CLAIMS.items():
        if fid not in used:
            problems.append(f'formation {fid} is claimed for {use} but empty')
    for r, e in enumerate(data['enemies']):
        for k in ('hp', 'atk', 'def', 'agi', 'level'):
            if not isinstance(e['fields'].get(k, 0), int):
                problems.append(f'enemy row {r}: {k} is not a number ({e["fields"].get(k)!r})')
    for fid, f in enumerate(data['formations']):
        mx = f['fields'].get('maximumCounts', [])
        mn = f['fields'].get('minimumCounts', [])
        ids = f['fields'].get('memberIds', [])
        if any(len(v) > 5 for v in (mn, mx, ids)):
            problems.append(f'formation {fid}: initializer exceeds five member kinds')
        # C array initializers zero-fill omitted entries; do not treat native
        # short arrays as missing data or silently ignore invalid counts.
        padded_min = (mn + [0] * 5)[:5]
        padded_max = (mx + [0] * 5)[:5]
        if any(type(a) is not int or type(b) is not int or not 0 <= a <= b <= SLOTS
               for a, b in zip(padded_min, padded_max)):
            problems.append(f'formation {fid}: invalid native count range')
        if sum(v for v in mx if isinstance(v, int)) > SLOTS:
            problems.append(f'formation {fid}: up to {sum(v for v in mx if isinstance(v, int))} enemies, more than {SLOTS} sprite slots')
        for m in f['fields'].get('memberIds', []):
            if type(m) is not int or not 0 <= m <= 255 or m >= len(data['enemies']):
                problems.append(f'formation {fid}: member row {m} is not in enemies.c')
    problems += registry.check(data, TBS)
    return dict(formations=len(data['formations']), next_formation=len(data['formations']),
                enemy_rows=len(data['enemies']), next_enemy_row=len(data['enemies']), next_free=registry.next_free(data),
                ashfall_formations=used, ashfall_enemy_rows=rows, claims=FORMATION_CLAIMS,
                flag_ranges={k: [hex(a), hex(b)] for k, (a, b) in FLAG_RANGES.items()}, problems=problems)


def curve(data=None):
    """Least-squares fit of log(stat) = a + b * level over the vanilla regular enemies (one action a round, not
    a boss by HP): the native growth Battleforge scales new rows along."""
    data = data or load()
    pts = []
    for r, e in enumerate(data['enemies'][:VANILLA_ROWS]):
        f = e['fields']
        if f.get('turns', 1) != 1 or not isinstance(f.get('level'), int) or f.get('level', 0) <= 0:
            continue
        if any(not isinstance(f.get(s), int) or f.get(s, 0) <= 0 for s in ('hp', 'atk', 'def', 'agi')):
            continue
        pts.append(f)
    # bosses with one action still stand far above the curve: drop the top 5 % by HP for their level
    fit = {}
    for s in ('hp', 'atk', 'def', 'agi'):
        xs = [p['level'] for p in pts]
        ys = [math.log(p[s]) for p in pts]
        n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
        b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        a = my - b * mx
        res = sorted(y - (a + b * x) for x, y in zip(xs, ys))
        fit[s] = dict(a=round(a, 4), b=round(b, 4), spread=round(res[int(0.9 * (n - 1))] - res[int(0.1 * (n - 1))], 3))
    fit['samples'] = len(pts)
    return fit


def at_level(fit, stat, level):
    return math.exp(fit[stat]['a'] + fit[stat]['b'] * level)


def propose(base_row, level, role='regular', name=None, row=None, data=None):
    """A new enemy row: the base row's abilities, elements, AI and drops, its stats moved along the native curve
    from its level to `level` (keeping how far above or below the curve it sat), then the role's multipliers."""
    data = data or load()
    if type(base_row) is not int or not 0 <= base_row < len(data['enemies']):
        raise ValueError('base enemy row outside table')
    if type(level) is not int or not 1 <= level <= 99:
        raise ValueError('level must be an integer in 1..99')
    fit = curve(data)
    base = data['enemies'][base_row]['fields']
    r = ROLE[role]
    out = dict(base)
    lv0 = base['level']
    for s in ('hp', 'atk', 'def', 'agi'):
        k = at_level(fit, s, level) / at_level(fit, s, lv0)
        mult = r['hp'] if s == 'hp' else r['atk'] if s == 'atk' else r['def_'] if s == 'def' else 1.0
        out[s] = max(1, round(base[s] * k * mult))
    if isinstance(base.get('pp'), int):
        out['pp'] = max(0, round(base['pp'] * at_level(fit, 'atk', level) / at_level(fit, 'atk', lv0)))
    out['level'] = level
    out['turns'] = max(base.get('turns', 1), r['turns'])
    for s in ('coins', 'experience'):
        if isinstance(base.get(s), int):
            out[s] = round(base[s] * at_level(fit, 'hp', level) / at_level(fit, 'hp', lv0) * (1 if role == 'regular' else 3 if role == 'elite' else 10))
    row = len(data['enemies']) if row is None else row
    if type(row) is not int or not 0 <= row <= 255:
        raise ValueError('enemy row must fit formation memberIds (u8)')
    if row > registry.ENEMY_ROW_MAX:
        raise ValueError(f'the game refuses enemy rows above {registry.ENEMY_ROW_MAX} (BattleUnit_Set)')
    for key in ('hp', 'pp', 'atk', 'def', 'agi', 'coins', 'experience'):
        if key in out and (type(out[key]) is not int or not 0 <= out[key] <= 65535):
            raise ValueError(f'{key}={out[key]} does not fit native u16; revise proposal')
    return dict(row=row, base_row=base_row, role=role, name=name or f'new_{row}', fields=out)


C_ORDER = ('name', 'level', 'hp', 'pp', 'atk', 'def', 'agi', 'luck', 'turns', 'hpRegen', 'ppRegen', 'items', 'counts',
           'elementPreset', 'targetStrategy', 'actionStrategy', 'itemActions', 'abilities', 'weakEffects', 'coins',
           'item', 'itemChance', 'experience')


def _c(v):
    if isinstance(v, list):
        return '{' + ', '.join(_c(x) for x in v) + '}'
    if isinstance(v, str) and (v.strip() == '' or not re.fullmatch(r'[A-Za-z_]\w*', v)):
        return json.dumps(v)
    return str(v)


def enemy_c(p, names=None):
    names = names or {}
    f = p['fields']
    lines = [f'    // Row {p["row"]} (ENEMY_ROW_{p["name"].upper()}): Battleforge proposal, {p["role"]} at level '
             f'{f["level"]}, scaled from row {p["base_row"]} ({names.get(p["base_row"], "?")}). PROVISIONAL: needs the',
             '    // combat simulator and a native battle before acceptance.', '    {']
    keys = [k for k in C_ORDER if k in f] + [k for k in f if k not in C_ORDER]
    lines += [f'        .{k} = {_c(f[k])},' for k in keys]
    lines.append('    },')
    return '\n'.join(lines)


def formation_c(fid, members, comment, layout=None):
    """members: [(row or ENEMY_ROW_ name, min, max)]; at most five kinds and SLOTS enemies."""
    if type(fid) is not int or fid < 0:
        raise ValueError('formation id must be non-negative')
    for row, mn, mx in members:
        if not (type(row) is int and 0 <= row <= 255 or isinstance(row, str) and (re.fullmatch(r'ENEMY_ROW_[A-Z0-9_]+', row) or row.isdecimal() and int(row) <= 255)):
            raise ValueError('member row must fit u8 or name an ENEMY_ROW_* symbol')
        if type(mn) is not int or type(mx) is not int:
            raise ValueError('counts must be integers')
    if not members or not any(m[2] > 0 for m in members):
        raise ValueError('formation must contain an enemy')
    if layout is not None and (type(layout) is not int or not 0 <= layout <= 255):
        raise ValueError('layout must fit u8')
    if len(members) > 5:
        raise ValueError('a formation holds at most five kinds of enemy')
    if sum(m[2] for m in members) > SLOTS:
        raise ValueError(f'up to {sum(m[2] for m in members)} enemies: more than {SLOTS} sprite slots')
    if any(not 0 <= m[1] <= m[2] for m in members):
        raise ValueError('each member needs 0 <= min <= max')
    lines = [f'    // {fid}: {comment}', '    {']
    if layout is not None:
        lines.append(f'        .layout = {layout},')
    lines += [f'        .memberIds = {{{", ".join(str(m[0]) for m in members)}}},',
              f'        .minimumCounts = {{{", ".join(str(m[1]) for m in members)}}},',
              f'        .maximumCounts = {{{", ".join(str(m[2]) for m in members)}}},', '    },']
    return '\n'.join(lines)


def estimate(row, party, data=None, enemy=None):
    """A first look at a fight, not a verdict: rounds for the party to fell the enemy with plain attacks, and the
    share of the party's HP one enemy round takes. Uses the source integer damage formula and four ordinary
    noncritical random rolls at neutral affinity. No AI, special attack hooks, healing, Djinn or Psynergy.
    party: {"members": [{"name", "level", "hp", "atk", "def", "agi"}...]} from a native readback."""
    data = data or load()
    e = enemy or data['enemies'][row]['fields']
    members = party['members']
    if not members or len(members) > 4:
        raise ValueError('estimate requires 1..4 living party members')
    for m in members:
        if any(type(m.get(k)) is not int or m[k] < (1 if k in ('hp', 'level') else 0) for k in ('hp', 'level', 'atk', 'def', 'agi')):
            raise ValueError('invalid living party member stats')
    if any(type(e.get(k)) is not int or e[k] < (1 if k in ('hp', 'level') else 0) for k in ('hp', 'level', 'atk', 'def', 'agi')):
        raise ValueError('invalid enemy stats')
    if type(e.get('turns', 1)) is not int or e.get('turns', 1) < 1:
        raise ValueError('enemy turns must be positive')
    points = combat_math.curve()
    hit_rolls = [combat_math.normal_rolls(m['atk'], e['def'], points=points) for m in members]
    hits = [sum(r)/len(r) for r in hit_rolls]
    party_round = sum(hits)
    rounds = e['hp'] / party_round
    taken_rolls = [combat_math.normal_rolls(e['atk'], m['def'], points=points) for m in members]
    taken = [sum(r)/len(r) for r in taken_rolls]
    turns = e.get('turns', 1)
    per_round = turns * sum(taken) / len(taken)
    total_hp = sum(m['hp'] for m in members)
    faster = sum(m['agi'] > e['agi'] for m in members)
    return dict(rounds_to_fell=round(rounds, 1), enemy_round_share_of_party_hp=round(per_round / total_hp, 3),
                enemy_round_share_of_weakest=round(per_round / min(m['hp'] for m in members), 3),
                focused_burst_share=max(round(turns * hit / m['hp'], 3) for hit, m in zip(taken, members)),
                regeneration_warning=e.get('hpRegen', 0) >= party_round,
                members_faster=faster, modeled_party_damage_per_round=party_round,
                party_damage_range=[sum(min(r) for r in hit_rolls),sum(max(r) for r in hit_rolls)],
                member_outgoing_rolls=hit_rolls, member_incoming_rolls=taken_rolls,
                source_hashes=combat_math.source_hashes(),
                note='neutral landed noncritical plain hits, uniform roll assumption; no special actor/target hooks, guard, action order or native battle acceptance')


def parties():
    return json.loads((Path(__file__).parent / 'parties.json').read_text())['parties']


def party_for(text):
    """A fixture file, or a level: the recorded party nearest it (a tie takes the lower)."""
    if not str(text).isdigit():
        return json.loads(Path(text).read_text())
    return min(parties(), key=lambda p: (abs(p['level'] - int(text)), p['level']))


def formation_foes(i, data):
    f = data['formations'][i]['fields']
    foes = [(row, n) for row, n in zip(f.get('memberIds', ()), f.get('maximumCounts', ())) if n]
    if not foes: raise ValueError(f'formation {i} is empty')
    return foes


def levels(foes, data=None):
    """[(row, count)] against every recorded party: rounds to clear them one at a time, and the share of the party's HP
    the first full enemy round takes. Plain attacks only, as estimate: a way to see where a fight sits, not a verdict."""
    data = data or load()
    if not foes or any(n < 1 for _, n in foes):
        raise ValueError('levels needs at least one enemy')
    out = []
    for p in parties():
        e = [(estimate(row, p, data), n) for row, n in foes]
        out.append(dict(level=p['level'], heroes=len(p['members']), rounds_to_fell=round(sum(r['rounds_to_fell'] * n for r, n in e), 1),
                        first_round_share_of_party_hp=round(sum(r['enemy_round_share_of_party_hp'] * n for r, n in e), 3),
                        worst_single_burst=max(r['focused_burst_share'] for r, _ in e)))
    return out


# --------------------------------------------------------------------------- CLI

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    sub.add_parser('inventory'); sub.add_parser('allocate'); sub.add_parser('curve')
    a = sub.add_parser('propose'); a.add_argument('base', type=int); a.add_argument('level', type=int)
    a.add_argument('--role', choices=list(ROLE), default='regular'); a.add_argument('--name'); a.add_argument('--row', type=int); a.add_argument('--owner', choices=list(registry.OWNERS))
    a = sub.add_parser('formation'); a.add_argument('id', type=int); a.add_argument('members', nargs='+')
    a.add_argument('--owner', choices=list(registry.OWNERS)); a.add_argument('--comment', default='Battleforge proposal'); a.add_argument('--layout', type=int)
    a = sub.add_parser('estimate'); a.add_argument('row', type=int); a.add_argument('--party', required=True, help='a fixture file, or a level')
    a = sub.add_parser('levels'); a.add_argument('foes', nargs='+', help='ROW, ROWxCOUNT or fID: a formation at its fullest')
    a = sub.add_parser('turn-order'); a.add_argument('contract', type=Path)
    a = sub.add_parser('summon-state'); a.add_argument('contract', type=Path)
    a = sub.add_parser('class-state'); a.add_argument('contract', type=Path)
    a = sub.add_parser('djinn-state'); a.add_argument('contract', type=Path)
    a = sub.add_parser('status-state'); a.add_argument('contract', type=Path)
    a = sub.add_parser('status-hit'); a.add_argument('contract', type=Path)
    a = sub.add_parser('status-application'); a.add_argument('contract', type=Path)
    a = sub.add_parser('item-consumption'); a.add_argument('contract', type=Path)
    a = sub.add_parser('reward-feedback'); a.add_argument('contract', type=Path)
    a = sub.add_parser('difficulty-feedback'); a.add_argument('contract', type=Path)
    a = sub.add_parser('status-damage'); a.add_argument('contract', type=Path)
    a = sub.add_parser('ai-selection'); a.add_argument('contract', type=Path)
    sub.add_parser('tactical-audit')
    a = sub.add_parser('tactics'); a.add_argument('contract', type=Path)
    a = sub.add_parser('align'); a.add_argument('--formation', type=int); a.add_argument('--preview')
    a.add_argument('--order', help='class ids left to right for --preview, as the battle draws them (e.g. 189,190,25)')
    a.add_argument('--strict', action='store_true', help='exit 1 when any problem is found')
    args = p.parse_args(argv)
    data = load()
    names = enemy_names(data['defines'])
    if args.cmd == 'inventory':
        print(json.dumps(dict(enemy_rows=len(data['enemies']), vanilla_rows=VANILLA_ROWS,
                              formations=len(data['formations']), zones=len(data['zones']),
                              ashfall_rows={r: names.get(r, e['comment'][:50]) for r, e in enumerate(data['enemies']) if r >= VANILLA_ROWS}),
                         indent=1))
    elif args.cmd == 'allocate':
        print(json.dumps(allocation(data), indent=1))
    elif args.cmd == 'curve':
        print(json.dumps(curve(data), indent=1))
    elif args.cmd == 'propose':
        row = args.row if args.row is not None else registry.next_free(data)[args.owner or 'ayre']['enemy_row']
        problems = registry.enemy_row_problems(row, data, args.owner)
        if problems:
            print('\n'.join('PROBLEM: ' + x for x in problems), file=sys.stderr)
            return 1
        print(enemy_c(propose(args.base, args.level, args.role, args.name, row, data), names))
    elif args.cmd == 'formation':
        ms = []
        for m in args.members:
            f = m.split(':') + ['1', '']
            mn = int(f[1]); mx = int(f[2]) if f[2] else mn
            ms.append((f[0], mn, mx))
        for x in registry.formation_problems(args.id, [m[0] for m in ms], data, args.owner):
            print('PROBLEM: ' + x, file=sys.stderr)
            bad = True
        if 'bad' in locals():
            return 1
        print(formation_c(args.id, ms, args.comment, args.layout))
    elif args.cmd == 'estimate':
        print(json.dumps(estimate(args.row, party_for(args.party), data), indent=1))
    elif args.cmd == 'levels':
        foes = []
        for f in args.foes:
            if f[0] == 'f': foes += formation_foes(int(f[1:]), data)
            else: foes.append((int(f.split('x')[0]), int((f.split('x') + ['1'])[1])))
        print('against ' + ', '.join(f'{n} x row {row}' for row, n in foes))
        print('party  heroes  rounds to win  HP lost in one enemy round  worst on one hero   (synthetic parties, plain attacks only)')
        for r in levels(foes, data):
            print(f"  {r['level']:2}      {r['heroes']}        {r['rounds_to_fell']:6}              {r['first_round_share_of_party_hp']:6.1%}                 {r['worst_single_burst']:6.1%}")
    elif args.cmd == 'turn-order':
        import turn_order
        try: print(json.dumps(turn_order.review(json.loads(args.contract.read_text())), indent=2))
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
    elif args.cmd == 'class-state':
        import djinn_state
        try:
            c=json.loads(args.contract.read_text())
            if set(c)!={'character','counts','childhood'}: raise ValueError('explicit class contract required')
            result=djinn_state.class_for(**c)
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'djinn-state':
        import djinn_state
        try: result = djinn_state.review(json.loads(args.contract.read_text()))
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'difficulty-feedback':
        import difficulty_feedback
        try: result = difficulty_feedback.review(json.loads(args.contract.read_text()), data)
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'reward-feedback':
        import reward_feedback
        try: result = reward_feedback.review(json.loads(args.contract.read_text()), data)
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'status-damage':
        import status_damage
        try: result = status_damage.review(json.loads(args.contract.read_text()))
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'status-hit':
        import status_hit
        try: result = status_hit.review(json.loads(args.contract.read_text()))
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'item-consumption':
        import item_consumption
        try: result = item_consumption.review(json.loads(args.contract.read_text()))
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'status-application':
        import status_application
        try: result = status_application.review(json.loads(args.contract.read_text()))
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'status-state':
        import status_state
        try: result = status_state.review(json.loads(args.contract.read_text()))
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'summon-state':
        import summon_state
        try: result = summon_state.review(json.loads(args.contract.read_text()))
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2))
    elif args.cmd == 'ai-selection':
        import ai_selection
        try: result = ai_selection.review(json.loads(args.contract.read_text()), data)
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2)); return 1
        print(json.dumps(result, indent=2)); return int(result['status'] != 'static_pass')
    elif args.cmd in ('tactical-audit', 'tactics'):
        import tactics
        try:
            res = tactics.audit(data) if args.cmd == 'tactical-audit' else tactics.review(json.loads(args.contract.read_text()), data)
        except (ValueError, KeyError, OSError, TypeError) as exc:
            print(json.dumps(dict(status='failed', reason=str(exc)), indent=2))
            return 1
        print(json.dumps(res, indent=2))
        return 0 if res['status'] == 'static_pass' else 1
    elif args.cmd == 'align':
        import alignment
        res = alignment.audit(data['defines'], names, data['formations'])
        if args.formation is not None:
            f = next((r for r in res['formations'] if r['formation'] == args.formation), None)
            first = data['defines'].get('ENEMY_ID_FIRST', 8)
            ids = [c for c, *_ in f['members']] if f else []
            print(json.dumps(dict(formation=f, enemies=[res['enemies'][c] for c in ids],
                                  native_rest_median=res['native_rest_median'], native_rest_range=res['native_rest_range'],
                                  problems=[p for p in res['problems'] if f'formation {args.formation}:' in p
                                            or any(f'class {c} ' in p for c in ids)]), indent=1, default=str))
            if args.preview and ids:
                order = [int(c) for c in args.order.split(',')] if args.order else ids
                alignment.preview(order, data['defines'], args.preview)
            if args.strict and (f is None or any(f'formation {args.formation}:' in p or any(f'class {c} ' in p for c in ids)
                                                 for p in res['problems'])):
                return 1
            return 0
        else:
            print(json.dumps(dict(native_rest_median=res['native_rest_median'], native_rest_range=res['native_rest_range'], problems=res['problems'],
                                  enemies=len(res['enemies']), formations_checked=len(res['formations'])), indent=1))
        if args.strict and res['problems']:
            return 1


if __name__ == '__main__':
    sys.exit(main())
