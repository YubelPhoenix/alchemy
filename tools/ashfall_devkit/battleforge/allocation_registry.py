#!/usr/bin/env python3
"""Who may use which enemy rows and formations, and whether the tables that use them are complete.

Approved by both developers on 2026-12-15 (docs/ashfall-allocation-registry.md). Read by battleforge.py (`allocate`,
`propose`, `formation`); `check` returns problems and never edits anything. The rules:

  1. ids come from the initializers, designated ones included; an id defined twice is an error (battleforge.parse_array);
  2. nothing may refer to an empty or reserved enemy row or formation: formations, encounter zones, declared names,
     and generator specs. An enemy that calls for help draws from its own formation, so this covers that path too;
  3. an enemy row arrives complete: nonzero level, HP and agility, a battle sprite, and a name mapping;
  4. the sentinel (name "\\xff" alone) is the last enemy entry, exactly once, and is nobody's row;
  5. enemy rows end at 242: BattleUnit_Set refuses the rest;
  6. new formations stay out of the level-matched picker, which stops at the base game's 379.
"""
import json
import re
from pathlib import Path

ENEMY_ROW_MAX = 242
VANILLA_ROWS, VANILLA_FORMATIONS = 164, 380
OWNERS = {'ayre': dict(enemy_rows=(184, 223), formations=(422, 469)), 'claude': dict(enemy_rows=(224, 242), formations=(470, 499))}
RESERVED_FORMATIONS = {421: ('claude', 'duel migration')}
# Contiguous append reserved for Claude's guardian; do not fill with placeholders.
APPEND_OWNER = {'enemy_rows': {189: 'claude'}, 'formations': {427: 'claude'}}
SENTINEL = '\\xff'


def _owner(kind, value):
    return APPEND_OWNER.get(kind, {}).get(value) or next(
        (o for o, r in OWNERS.items() if r[kind][0] <= value <= r[kind][1]), None)


def is_sentinel(entry):
    return set(entry['fields']) == {'name'} and entry['fields']['name'].lower() == SENTINEL


def next_free(data):
    """The next unused id in each developer's range, None when it is full. Formation 421 is never offered."""
    out = {}
    for o, r in OWNERS.items():
        rows, forms = data['enemies'], data['formations']
        def available(kind, entries):
            a, b = r[kind]
            candidates = sorted(set(range(a, b + 1)) | set(APPEND_OWNER[kind]))
            return next((k for k in candidates if _owner(kind, k) == o and
                         (k >= len(entries) or not entries[k]['fields'])), None)
        out[o] = dict(enemy_row=available('enemy_rows', rows),
                      formation=available('formations', forms))
    return out


def enemy_row_problems(row, data, owner=None):
    """Why a new enemy may not take this row."""
    if row is None:
        return ['that range is full']
    if row > ENEMY_ROW_MAX:
        return [f'enemy row {row}: the game refuses rows above {ENEMY_ROW_MAX}']
    out, who = [], _owner('enemy_rows', row)
    if row < len(data['enemies']) and data['enemies'][row]['fields']:
        out.append(f'enemy row {row} is already used')
    elif who is None:
        out.append(f'enemy row {row} is in neither developer\'s range')
    if owner and who and who != owner:
        out.append(f'enemy row {row} belongs to {who}')
    return out


def formation_problems(fid, members, data, owner=None):
    """Why a new formation may not take this id, or may not hold these members."""
    out = []; who = RESERVED_FORMATIONS.get(fid, (None,))[0] or _owner('formations', fid)
    if fid < len(data['formations']) and data['formations'][fid]['fields']:
        out.append(f'formation {fid} is already used')
    elif fid < VANILLA_FORMATIONS:
        out.append(f'formation {fid} is an empty base-game id, inside the level-matched picker')
    elif who is None:
        out.append(f'formation {fid} is in neither developer\'s range')
    if fid in RESERVED_FORMATIONS and owner != RESERVED_FORMATIONS[fid][0]:
        out.append(f'formation {fid} is reserved: {RESERVED_FORMATIONS[fid][1]}')
    elif owner and who and who != owner:
        out.append(f'formation {fid} belongs to {who}')
    for m in members:
        row = data['defines'].get(m) if isinstance(m, str) and not m.isdecimal() else int(m)
        if row is None:
            out.append(f'{m} is not defined')
        elif (not 0 <= row <= ENEMY_ROW_MAX or row >= len(data['enemies'])
              or not data['enemies'][row]['fields'] or is_sentinel(data['enemies'][row])):
            out.append(f'enemy row {m} does not exist yet: add the enemy, its sprite and its name first')
    return out


def named_rows(tbs, defs):
    """Enemy rows party.c gives a name of their own, or lets fall through to a real MsgEnemyName entry."""
    text = (tbs / 'src/game/game/party.c').read_text()
    i = text.find('Message_DecodeRawFar(index =='); expr = text[i:text.index('name, 15)', i)] if i >= 0 else ''
    value = lambda s: int(s) if s.isdecimal() else defs.get(s)
    rows = {value(m) for m in re.findall(r'index == (\w+)', expr)}
    for a, b in re.findall(r'index >= (\w+) && index <= (\w+)', expr):
        if value(a) is not None and value(b) is not None:
            rows |= set(range(value(a), value(b) + 1))
    return rows | set(range(VANILLA_ROWS))


def check(data, tbs):
    """Problems with the tables as they stand."""
    import battleforge as bf
    tbs = Path(tbs); out = []; rows, forms, defs = data['enemies'], data['formations'], data['defines']
    try:
        raw = bf.parse_array(tbs / 'src/game/enemies.c', 'gEnemy_Definitions', defs); sprites = bf.parse_array(tbs / 'src/battle/battle_sprites.c', 'gBattleSprites', defs)
    except ValueError as e:
        return [str(e)]
    marks = [k for k, e in enumerate(raw) if is_sentinel(e)]
    if marks != [len(raw) - 1]:
        out.append(f'the enemy sentinel must be the last entry, exactly once; found at {marks} of {len(raw)}')
    live = {k for k, e in enumerate(rows) if e['fields'] and not is_sentinel(e)}
    first = defs.get('ENEMY_ID_FIRST', 8); names = named_rows(tbs, defs)
    for k in sorted(live - set(range(VANILLA_ROWS))):
        f = rows[k]['fields']
        if k > ENEMY_ROW_MAX:
            out.append(f'enemy row {k}: the game refuses rows above {ENEMY_ROW_MAX}')
        low = [s for s in ('level', 'hp', 'agi') if not f.get(s)]
        if low:
            out.append(f'enemy row {k}: {", ".join(low)} is zero or missing')
        if k + first >= len(sprites) or not sprites[k + first]['fields'].get('animation'):
            out.append(f'enemy row {k} has no battle sprite (gBattleSprites[{k + first}])')
        if k not in names:
            out.append(f'enemy row {k} has no name mapping in party.c')
    last = _last_row(tbs, defs)
    if last is not None and live and last != max(live):
        out.append(f'ENEMY_ROW_LAST is {last}; the last enemy is row {max(live)}')
    holes = sorted(set(range(max(live, default=-1) + 1)) - live)
    if holes:
        out.append(f'empty enemy rows below ENEMY_ROW_LAST load as 0 HP enemies: {holes[:8]}')
    real = {k for k, e in enumerate(forms) if e['fields']}
    for k in sorted(real):
        for m in forms[k]['fields'].get('memberIds', []):
            if type(m) is not int:
                out.append(f'formation {k}: member row {m} is undefined')
            elif m not in live or m > ENEMY_ROW_MAX:
                out.append(f'formation {k}: member row {m} is empty, reserved or outside the playable range')
    for z, e in enumerate(data.get('zones', [])):
        for v in e['fields'].get('enemies', []) if isinstance(e['fields'].get('enemies'), list) else []:
            if type(v) is int and v and v not in real:
                out.append(f'encounter zone {z}: formation {v} is empty')
    for n, v in sorted(defs.items()):
        if n.startswith('FORMATION_') and v >= VANILLA_FORMATIONS and v not in real:
            out.append(f'{n} = {v} names an empty formation')
        if n.startswith('ENEMY_ROW_') and n != 'ENEMY_ROW_LAST' and v not in live:
            out.append(f'{n} = {v} names an empty enemy row')
    out += spec_problems(tbs.parents[1], defs, real) + picker_problems(tbs)
    return out


def _last_row(tbs, defs):
    m = re.search(r'#define\s+ENEMY_ROW_LAST\s+(\w+)', (tbs / 'include/heart_campaign.h').read_text())
    return None if not m else int(m[1]) if m[1].isdecimal() else defs.get(m[1])


def spec_problems(root, defs, real):
    """Generator specs and quest configs that start a battle the game does not have."""
    out = []
    for d in ('tools/ashfall_devkit/quest/examples', 'tools/ashfall_devkit/map_factory/specs'):
        for p in sorted((root / d).rglob('*.json')) if (root / d).is_dir() else []:
            for m in sorted(set(re.findall(r'"formation"\s*:\s*"?(\w+)', p.read_text()))):
                v = int(m) if m.isdecimal() else defs.get(m)
                if v not in real:
                    out.append(f'{p.relative_to(root)}: formation {m} is empty or undefined')
    return out


def picker_problems(tbs):
    """The level-matched picker chooses by an index range of its own; it must not reach new formations."""
    text = (tbs / 'src/battle/battle/formation.c').read_text(); i = text.find('BattleFormation_SelectLevelMatchedCandidate(')
    body = text[i:text.find('\n}', i)] if i >= 0 else ''
    top = max((int(v, 0) for v in re.findall(r'(?:<=?|>=?)\s*(0x[0-9a-fA-F]+|\d+)\b', body)), default=0)
    if i < 0 or 'FORMATION_COUNT' in body or top > VANILLA_FORMATIONS:
        return ['the level-matched picker may reach formations above 379; review BattleFormation_SelectLevelMatchedCandidate']
    return []


if __name__ == '__main__':
    import battleforge
    d = battleforge.load(); r = check(d, battleforge.TBS)
    print(json.dumps(dict(problems=r, next_free=next_free(d), reserved={k: v[1] for k, v in RESERVED_FORMATIONS.items()}), indent=1))
    raise SystemExit(bool(r))
