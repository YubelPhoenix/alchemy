#!/usr/bin/env python3
"""Does something live in every dungeon and on all the open ground?     encounters.py [--list]
(The author, 30 December 2026: "You need to make sure your adding enemies to dungeons and world map areas before you complete them"; "I have to stress they need movesets"; "golden does different setup with enemies too".)
empty   a place of ours with no rule in encounter_rules.s and no reason in encounters.json
hushed  a place with a rule whose scene sets FLAG_NO_ENCOUNTERS_IN_AREA on every way in
same    a place with fewer than five different groups to meet
alone   an area where every group is of one kind only
plain   an enemy of ours (row 195 on) that is met in these places and has fewer than two moves of its own kind besides the attack
stale   encounters.json gives a reason for a place that is not there, or that has a rule"""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import play; S = play.SRC; H = (play.ROOT/'games/tbs/include/heart_campaign.h').read_text(); FIRST = 0xba
D = {k: int(v) for k, v in re.findall(r'#define ((?:ENEMY_ROW|FORMATION)_\w+) (\d+)\b', H)}
def val(x): x = x.strip(); return int(x) if x.isdigit() else D.get(x, -1)
def places():
    out = []
    for n, row in re.findall(r'^\s*scene (\w+), *\w+, *\w+, *\w+, *(\w+)', (S/'field/scenes.s').read_text(), re.M):
        if re.fullmatch(r'0x[0-9a-f]+|\d+', row) and int(row, 0) >= FIRST and n != 'LowerWorld': out.append(n)
    return out
def formations():
    s = (S/'battle/formations.c').read_text(); s = s[s.index('gFormations[]'):]; s = s[s.index('{')+1:]; out = {}; n = -1; deep = at = 0
    for m in re.finditer(r'\[(\w+)\] = |([{}])', s):
        if m[1]: n = val(m[1])-1 if deep == 0 else n
        elif m[2] == '{':
            if deep == 0: n += 1; at = m.end()
            deep += 1
        else:
            deep -= 1
            if deep < 0: break
            if deep == 0:
                b = s[at:m.start()]; q = re.search(r'memberIds = \{(.*?)\}', b); c = re.search(r'maximumCounts = \{(.*?)\}', b); out[n] = [val(a) for a, k in zip(q[1].split(','), c[1].split(',')) if k.strip() != '0'] if q and c else []
    return out
def zones(): return re.findall(r'\n    \{(0\}|\n.*?\n    \}),', (S/'overworld/encounter_zones.c').read_text().split('gEncounterZones[] = {')[1], re.S)
def check():
    out = []; rules = {n: int(z) for n, z in re.findall(r'^\s*encounter_rule (\w+), *-?\w+, *-?\w+, *\d, *(\d+)', (S/'overworld/encounter_rules.s').read_text(), re.M)}; why = json.loads((HERE/'encounters.json').read_text()); P = places(); F = formations(); Z = zones(); met = set()
    for n in P:
        if n not in rules and n not in why: out.append(f'empty   {n}')
    out += [f'stale   {n}' for n in why if n not in P or n in rules]
    ours = {z for n, z in rules.items() if n in P} | {int(v) for v in re.findall(r'ENCOUNTER_ZONE_(?:NERETH_GROUND|ZEALANDIA_GROUND|NAMARIS_GROUND|NERETH_SEA) = (\d+)', (play.ROOT/'games/tbs/include/unit/overworld/overworld.h').read_text())}
    for z in sorted(ours):
        g = [val(x) for x in re.search(r'enemies = \{(.*?)\}', Z[z])[1].split(',')]; names = ', '.join(n for n, q in rules.items() if q == z) or 'open ground'
        if len(set(g)) < 5: out.append(f'same    zone {z} ({names}): {len(set(g))} groups')
        if not any(len(set(F.get(f, []))) > 1 for f in g): out.append(f'alone   zone {z} ({names})')
        met |= {r for f in g for r in F.get(f, [])}
    rows = re.findall(r'\n    \{(.*?)\n    \},', (S/'game/enemies.c').read_text().split('gEnemy_Definitions[]')[1], re.S)
    for r in sorted(met):
        if r >= 195:
            a = {x.strip() for x in re.search(r'\.abilities = \{(.*?)\}', rows[r], re.S)[1].split(',')} - {'ABILITY_ATTACK', ''}
            if len(a) < 2: out.append(f'plain   row {r}: {sorted(a)}')
    for f, n in (('scene/cathedral.c', 'Cathedral'), ('scene/foundry.c', 'Foundry'), ('scene/violet_forest.c', 'VioletForest'), ('scene/forbidden_sanctum.inc', 'ForbiddenSanctum')):
        if re.search(r'^  GameFlag_Set\(FLAG_NO_ENCOUNTERS_IN_AREA\);', (S/f).read_text(), re.M): out.append(f'hushed  {n}')
    if '--list' in sys.argv: [print(f'{n:34s} zone {rules[n]}' if n in rules else f'{n:34s} {why.get(n, "?")}') for n in P]
    return out
if __name__ == '__main__':
    bad = check(); print('\n'.join(bad) if bad else 'something lives in every dungeon and on all the open ground'); sys.exit(1 if bad else 0)
