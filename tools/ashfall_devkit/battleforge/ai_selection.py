"""Source-backed ordinary enemy action selection and refusal replay.
Explicit RNG rolls and target eligibility observations; no simulation of
random targeting, items, scripted formations, or special boss policies.
"""
import hashlib
from pathlib import Path
import tactics as t
import battleforge as bf

TARGET_EXEC=bf.TBS/'src/battle/battle/target_exec.c'
# Narrow supported ordinary rows: no custom hooks, no item actions. Other
# rows require an explicit policy review, not optimistic default behavior.
ORDINARY_ROWS=frozenset(range(1,14))|{15,16,17,18,19,20,24,25,26,27,28,29}

def weighted(roll, weights):
    t.integer(roll,'RNG byte',0,255)
    total=0
    for i,w in enumerate(weights):
        total+=w
        if roll<total:return i
    return 0

def choose_slot(strategy, weights, memory, roll, retry):
    t.integer(memory,'AI memory',0,0xffffffff)
    if strategy in t.STRATEGIES[:3]:
        return weighted(roll,weights[t.STRATEGIES.index(strategy)]),memory
    if strategy=='RANDOM_START' and not memory&1:
        t.integer(roll,'RNG byte',0,255);memory=(memory&~15)|((roll&7)<<1)|1
    if strategy not in ('RANDOM_START','IN_ORDER'):raise ValueError('unsupported selection strategy')
    slot=(memory>>1)&7
    if retry:memory=(memory&~14)|(((slot+1)&7)<<1)
    return slot,memory

def review(contract,data=None):
    required={'schema','mode','row','memory','retry','pp','sealed','challenged','picks'}
    if set(contract)!=required or contract['schema']!=1 or contract['mode']!='ordinary_no_items_no_hooks':raise ValueError('explicit ordinary no-item/no-hook contract required')
    row=t.integer(contract['row'],'row',0,182)
    if row not in ORDINARY_ROWS:raise ValueError('enemy row not reviewed for ordinary policy')
    data=data or bf.load();tables=t.native_tables();ids,abilities,weights=tables;desc=t.describe(row,data,tables);enemy=data['enemies'][row]['fields']
    if enemy.get('itemActions',0):raise ValueError('item policy unsupported')
    pp=t.integer(contract['pp'],'PP',0,65535);memory=t.integer(contract['memory'],'AI memory',0,0xffffffff)
    retry=contract['retry'];sealed=contract['sealed'];challenged=contract['challenged']
    if any(type(x) is not bool for x in (retry,sealed,challenged)):raise ValueError('boolean phase/status required')
    picks=contract['picks'];target=enemy.get('targetStrategy','TARGET_STRATEGY_MOST_HP')
    if target not in ('TARGET_STRATEGY_MOST_HP','TARGET_STRATEGY_MOST_MAX_HP','TARGET_STRATEGY_RANDOM'):raise ValueError('unsupported target strategy')
    if not isinstance(picks,list) or not 1<=len(picks)<=18:raise ValueError('1..18 candidate observations required')
    attempts=[];result=None
    for i,p in enumerate(picks):
        if set(p)!={'roll','target_eligible'} or type(p['target_eligible']) is not bool:raise ValueError('explicit target eligibility required')
        slot,memory=choose_slot(desc['strategy'],weights,memory,p['roll'],retry);s=desc['slots'][slot];aid=s['ability'];effect=s['effect'];reason=None
        if effect in ('ABILITY_EFFECT_DEFEND','ABILITY_EFFECT_TOTAL_DEFENSE'):cmd='total_defense' if effect.endswith('TOTAL_DEFENSE') else 'defend'
        elif effect=='ABILITY_EFFECT_FLEE':cmd='flee'
        else:cmd='attack' if aid==ids['ABILITY_ATTACK'] else 'enemy_ability'
        if s['target'] not in ('ABILITY_TARGET_FOES','ABILITY_TARGET_ALLIES','ABILITY_TARGET_SELF','ABILITY_TARGET_ONE'):
            raise ValueError('unsupported target mode')
        if not retry and cmd not in ('defend','total_defense'):
            # Native gather defers non-guard moves. Flee has its own command.
            result='gather_flee' if cmd=='flee' else 'gather_enemy_ability'
        else:
            psy=s['pp']!=0 or aid==ids['ABILITY_PSY_DRAIN']
            if psy:
                cmd='psynergy'
                if s['pp']>pp and target!='TARGET_STRATEGY_MOST_HP':reason='insufficient_pp'
                elif sealed and target=='TARGET_STRATEGY_RANDOM':reason='sealed'
            if not reason and cmd=='flee' and challenged:reason='challenged'
            if not reason and retry and cmd in ('defend','total_defense'):reason='guard_at_dispatch'
            if not reason and (s['target']=='ABILITY_TARGET_FOES' or s['target']=='ABILITY_TARGET_ALLIES' or s['target']=='ABILITY_TARGET_SELF') and not p['target_eligible']:reason='no_eligible_target'
            if not reason:result=cmd
            elif not retry:result=cmd
            elif i==17:result='fallback_defend'
        attempts.append(dict(index=i,slot=slot,ability=aid,command=cmd,reason=reason,memory=memory))
        if result is not None:
            if i!=len(picks)-1:raise ValueError('unused observations after selection')
            break
    return dict(status='static_pass' if result else 'incomplete',row=row,result=result,attempts=attempts,memory=memory,scope='explicit rolls and target eligibility; ordinary non-scripted no-item rows only; not native battle outcome',sources={str(p.relative_to(bf.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (t.AI,t.BOSS,t.WEIGHTS,t.ABILITY,t.IDS,bf.ENEMIES,TARGET_EXEC)})
