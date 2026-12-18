"""Read-only source-backed tactical contracts; never generates runtime AI.

Slot weights and nominal PP demand are not executed turns. Target eligibility,
retry picks, status, elemental damage, items and runtime boss overrides require
native evidence. Phase proposals and stat sensitivity are diagnostic only.
"""
import hashlib
import re
import sys

import battleforge as bf

ABILITY = bf.TBS / 'src/game/abilities.c'
IDS = bf.TBS / 'include/ability_ids.h'
WEIGHTS = bf.TBS / 'src/battle/battle_data.s'
AI = bf.TBS / 'src/battle/battle/enemy_ai.c'
BOSS = bf.TBS / 'src/battle/battle/boss_ai.c'
STRATEGIES = ('EVEN', 'FALLING', 'FIRST_FAVOURED', 'RANDOM_START', 'IN_ORDER', 'NEXT_PICK', 'SAME')
DAMAGE = {'ATTACK', 'ATTACK_MULTIPLIED', 'DAMAGE', 'ENEMY_DAMAGE', 'SUMMON'}


def native_tables():
    # Reuse the combat exporter's alias normalization rather than guessing IDs.
    if str(bf.ROOT) not in sys.path:
        sys.path.insert(0, str(bf.ROOT))
    from tools.qa.combat_data_export import enum_ids
    ids = enum_ids(IDS.read_text())
    abilities = bf.parse_array(ABILITY, 'gAbilityDefinitions')
    body = WEIGHTS.read_text().split('gBattleAI_ActionWeights:', 1)[1]
    weights = [[int(v.strip(), 0) for v in x.split(',')]
               for x in re.findall(r'^\s*\.byte\s+([^\n]+)', body, re.M)[:3]]
    if len(weights) != 3 or any(len(w) != 8 or sum(w) != 256 or min(w) < 0 for w in weights):
        raise ValueError('unexpected native AI weight table')
    return ids, abilities, weights


def integer(value, label, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f'{label} must be an integer in {low}..{high}')
    return value


def describe(row, data, tables):
    integer(row, 'enemy row', 0, len(data['enemies']) - 1)
    ids, abilities, weights = tables
    enemy = data['enemies'][row]['fields']
    raw = enemy.get('abilities', [])
    if not isinstance(raw, list) or len(raw) > 8:
        raise ValueError(f'row {row}: invalid ability slots')
    slots = []
    mask = integer(enemy.get('itemActions', 0), 'item mask', 0, 255)
    for i, token in enumerate(raw + [0] * (8 - len(raw))):
        aid = ids.get(token, token) if isinstance(token, str) else token
        integer(aid, f'row {row} slot {i} ability {token}', 0, len(abilities)-1)
        a = abilities[aid]; f = a['fields']
        formula = re.findall(r'\bABILITY_FORMULA_([A-Z_]+)\b', str(f.get('flags', '')))
        if len(formula) > 1:
            raise ValueError(f'ability {aid}: ambiguous formula')
        pp = integer(f.get('ppCost', 0), 'PP cost', 0, 255)
        power = integer(f.get('power', 0), 'power', 0, 65535)
        kind = formula[0] if formula else 'UNSPECIFIED'
        target = f.get('targetMode', 'UNSPECIFIED')
        # "Nothing" (ID 0) is not a damaging move; neither are no-power slots.
        pressure = aid != 0 and kind in DAMAGE and target == 'ABILITY_TARGET_FOES' and (power > 0 or kind == 'ATTACK')
        slots.append(dict(slot=i, ability=aid, name=a['comment'], formula=kind,
                          target=target, range=f.get('range', 0), pp=pp, power=power,
                          effect=f.get('effect', 'ABILITY_EFFECT_NONE'), item_slot=bool(mask & (1 << i)),
                          damaging_candidate=pressure))
    strategy = enemy.get('actionStrategy', 'ACTION_STRATEGY_EVEN')
    if strategy not in ['ACTION_STRATEGY_' + s for s in STRATEGIES]:
        raise ValueError(f'row {row}: unknown action strategy {strategy}')
    kind = strategy.removeprefix('ACTION_STRATEGY_')
    turns = integer(enemy.get('turns', 0), 'turns', 0, 255)
    pp = integer(enemy.get('pp', 0), 'enemy PP', 0, 65535)
    regen = integer(enemy.get('ppRegen', 0), 'PP regen', 0, 255)
    result = dict(row=row, name=data['enemies'][row]['comment'], strategy=kind, turns=turns,
                  initial_pp=pp, pp_regen=regen, slots=slots,
                  zero_pp_pressure_slots=[s['slot'] for s in slots if s['damaging_candidate'] and s['pp']==0 and not s['item_slot']],
                  distinct_abilities=len({s['ability'] for s in slots if s['ability']}),
                  native_status='unverified')
    if kind in STRATEGIES[:3]:
        w = weights[STRATEGIES.index(kind)]
        result['initial_pick_weight_units'] = {str(s['ability']): sum(w[t['slot']] for t in slots if t['ability']==s['ability']) for s in slots}
        result['weighted_requested_pp_per_action'] = sum(w[s['slot']]*s['pp'] for s in slots)/256
    if kind in ('IN_ORDER','RANDOM_START'):
        result['nominal_eight_pick_pp'] = sum(s['pp'] for s in slots)
        result['nominal_cycle'] = [dict(slot=s['slot'], ability=s['ability'], name=s['name'], pp=s['pp']) for s in slots]
        if kind == 'IN_ORDER':
            # Exact order in the source list, ignoring all rejected choices.
            # Track an assumed starting-full pool and end-of-round regeneration.
            # A deficit is a demand warning, never an executed fallback.
            remaining = pp
            ledger = []
            for i, slot in enumerate(slots):
                affordable = slot['pp'] <= remaining
                ledger.append(dict(slot=i, round=i//turns+1 if turns else None, pp_before=remaining,
                                   requested=slot['pp'], affordable_if_picked=affordable))
                if affordable:
                    remaining -= slot['pp']
                if turns and (i+1)%turns==0:
                    remaining = min(pp, remaining+regen)
            result['nominal_first_cycle_budget'] = ledger
            result['nominal_first_cycle_unaffordable_slots'] = [v['slot'] for v in ledger if not v['affordable_if_picked']]
    return result


def phase_review(phases, row):
    """Integer inclusive HP bands partition 1..100; no runtime installation."""
    if not isinstance(phases, list) or not phases:
        raise ValueError('phases must be a nonempty list')
    expected = 1
    names = set()
    reports = []
    for p in phases:
        if not isinstance(p, dict) or set(p) != {'name','min_hp_percent','max_hp_percent','slots','fallback_slot'}:
            raise ValueError('invalid phase fields')
        name = p['name']
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError('invalid or duplicate phase name')
        names.add(name)
        lo = integer(p['min_hp_percent'], 'minimum HP percent', 1, 100)
        hi = integer(p['max_hp_percent'], 'maximum HP percent', lo, 100)
        if lo != expected:
            raise ValueError('phase bands overlap, have gaps, or are unordered')
        expected = hi+1
        picks = p['slots']
        if not isinstance(picks, list) or not picks or len(picks)>32:
            raise ValueError('phase needs 1..32 planned slot picks')
        chosen = [row['slots'][integer(s,'phase slot',0,7)] for s in picks]
        if any(s['ability']==0 or s['item_slot'] for s in chosen):
            raise ValueError('phase contains empty or item-controlled slot')
        fallback = row['slots'][integer(p['fallback_slot'],'fallback slot',0,7)]
        if fallback['pp'] or fallback['item_slot'] or not fallback['damaging_candidate']:
            raise ValueError('phase fallback must be a zero-PP damaging non-item slot')
        demand = sum(s['pp'] for s in chosen)
        reports.append(dict(name=name, hp_percent=[lo,hi], abilities=[s['ability'] for s in chosen],
                            requested_pp=demand, exceeds_starting_pp=demand>row['initial_pp'],
                            fallback_ability=fallback['ability']))
    if expected != 101:
        raise ValueError('phase bands must cover all living HP percentages')
    return reports


def review(contract, data=None, tables=None):
    if not isinstance(contract,dict) or contract.get('schema') != 1 or set(contract) - {'schema','row','expected_abilities','phases','parties','label'}:
        raise ValueError('invalid tactical contract')
    data = data if data is not None else bf.load()
    tables = tables if tables is not None else native_tables()
    row = describe(contract.get('row'), data, tables)
    expected = contract.get('expected_abilities')
    if not isinstance(expected,list) or any(type(a) is not int for a in expected) or expected != [s['ability'] for s in row['slots']]:
        raise ValueError('expected ability list does not match current source')
    if not row['turns']:
        raise ValueError('selected enemy has no modeled actions')
    phases = phase_review(contract['phases'],row) if 'phases' in contract else []
    parties = contract.get('parties', [])
    if not isinstance(parties,list) or not parties or len(parties)>32:
        raise ValueError('provide 1..32 explicit party fixtures')
    out = []
    labels = set()
    enemy = data['enemies'][row['row']]['fields']
    for p in parties:
        if not isinstance(p,dict) or set(p) != {'label','members'} or not isinstance(p['label'],str) or not p['label'] or p['label'] in labels:
            raise ValueError('invalid or duplicate party label')
        labels.add(p['label'])
        if not isinstance(p['members'], list) or any(not isinstance(m,dict) for m in p['members']):
            raise ValueError('invalid party member list')
        # One shared source-backed neutral-hit arithmetic; not a native battle prediction.
        estimate = bf.estimate(row['row'],p,data)
        damage = estimate['modeled_party_damage_per_round']
        regen = enemy.get('hpRegen',0)
        net = damage-regen
        out.append(dict(label=p['label'], party_size=len(p['members']), plain_attack_estimate=estimate,
                        modeled_attack_damage_per_round=round(damage,2), hp_regen=regen,
                        modeled_net_damage_per_round=round(net,2),
                        net_attrition_rounds=round(enemy['hp']/net,2) if net>0 else None))
    source_hashes = {str(p.relative_to(bf.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in (ABILITY,IDS,WEIGHTS,AI,BOSS,bf.ENEMIES)}
    source_hashes.update(bf.combat_math.source_hashes())
    return dict(schema=1,status='static_pass',native_status='unverified',source_hashes=source_hashes,
                enemy=row,phase_proposals=phases,party_comparisons=out,
                scope='Source table and proposed phase contract only. No runtime AI or battle simulation. Initial weights exclude retries, items and boss overrides; requested PP is not spent PP; Neutral noncritical plain-hit estimates use source integer arithmetic and exclude skills, special actor/target hooks, healing, elemental effects and turn sequencing.')


def audit(data=None,tables=None):
    data = data if data is not None else bf.load()
    tables = tables if tables is not None else native_tables()
    errors=[]; rows=[]
    for i in range(len(data['enemies'])):
        try: rows.append(describe(i,data,tables))
        except ValueError as e: errors.append(f'row {i}: {e}')
    return dict(status='failed' if errors else 'static_pass',native_status='unverified',
                enemy_rows=len(data['enemies']), reviewed_rows=len(rows), ability_rows=len(tables[1]),
                resolved_slots=sum(len(r['slots']) for r in rows), problems=errors,
                review_only_rows_without_zero_pp_pressure=[r['row'] for r in rows if r['turns'] and not r['zero_pp_pressure_slots']],
                rows=rows)
