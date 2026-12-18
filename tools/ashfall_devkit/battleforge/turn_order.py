"""Ordinary command-round priority and stable sorting, source-backed.

Inputs are explicit pre-sort entries in native gather order. Enemy shuffle,
RNG state, command eligibility, Ash Jenna rush and other boss hooks are not
predicted. No game changes or claims of native execution.
"""
from pathlib import Path
import hashlib
import re
from combat_math import integer

ROOT=Path(__file__).resolve().parents[3]
ROUND=ROOT/'games/tbs/src/battle/battle/round.c'
PARTY=ROOT/'games/tbs/src/window/screens/party_commands.c'
SESSION=ROOT/'games/tbs/include/battle/battle_session.h'
UNIT=ROOT/'games/tbs/include/battle/battle_unit.h'
DJINN=ROOT/'games/tbs/src/game/djinn_table.c'
DJINN_RUNTIME=ROOT/'games/tbs/src/game/game/djinn.c'
ABILITY=ROOT/'games/tbs/src/game/abilities.c'
IDS=ROOT/'games/tbs/include/ability_ids.h'
DJINN_IDS=ROOT/'games/tbs/include/djinn_ids.h'


def constant(path,name):
    m=re.search(r'\b'+name+r'\s*(?:=\s*|\s+)(\d+)\b',path.read_text())
    if not m: raise ValueError(f'Native constant missing: {name}')
    return int(m[1])


def party_priority(agi,roll,repeat=False):
    integer(agi,0,999,'ordinary agility');integer(roll,0,65535,'Random16')
    if type(repeat) is not bool:raise ValueError('repeat must be boolean')
    priority=agi+((agi*roll)>>20)
    return priority//2 if repeat else priority


def enemy_priority(agi,repeat=False):
    integer(agi,0,999,'ordinary agility')
    if type(repeat) is not bool:raise ValueError('repeat must be boolean')
    return agi//2 if repeat else agi


def source_djinn_effects():
    # Share Progressionforge's real Djinn/ability inventory instead of assuming
    # the vanilla names in enum comments still identify current Ashfall effects.
    import sys
    devkit=str(ROOT/'tools/ashfall_devkit')
    if devkit not in sys.path:sys.path.insert(0,devkit)
    import progressionforge
    from tactics import native_tables
    data=progressionforge.load(); _,abilities,_=native_tables()
    effects={}
    for d in data['djinn']:
        if not d['named_id']:continue
        f=abilities[d['ability']]['fields']; token=f.get('effect','ABILITY_EFFECT_NONE')
        value=constant(UNIT,token) if isinstance(token,str) else integer(token,0,255,'Djinn effect')
        effects[d['id']]=dict(name=d['name'],ability=d['ability'],effect=value)
    return effects


def review(contract):
    if set(contract)!={'schema','mode','actions'} or contract['schema'] not in (1,2) or contract['mode']!='ordinary_nonboss':
        raise ValueError('Explicit ordinary_nonboss contract required; special hooks unsupported')
    actions=contract['actions']
    if not isinstance(actions,list) or not 1<=len(actions)<=24:raise ValueError('1..24 gathered actions required')
    guard_effects={constant(UNIT,'ABILITY_EFFECT_'+name) for name in ('DEFEND','TOTAL_DEFENSE','GROUND')}
    bonus=constant(ROUND,'DJINN_FIRST_PRIORITY'); djinn=constant(SESSION,'COMMAND_DJINN')
    source_mode=contract['schema']==2
    effects=source_djinn_effects() if source_mode else {}
    rows=[]
    for i,a in enumerate(actions):
        if set(a)!={'unit','priority','command','djinn_id' if source_mode else 'djinn_effect'}:raise ValueError('invalid pre-sort action fields')
        unit=integer(a['unit'],0,133,'unit');priority=integer(a['priority'],0,1061,'ordinary gathered priority');command=integer(a['command'],0,99,'command')
        if unit not in (*range(8),*range(128,134)) or command not in (*range(9),99):raise ValueError('invalid ordinary unit or command')
        effect=a['djinn_id' if source_mode else 'djinn_effect']
        resolved=None
        if source_mode and effect is not None:
            if type(effect) is not int or effect not in effects:raise ValueError('Djinn must be a named source row')
            resolved=effects[effect];effect=resolved['effect']
        if command==djinn:
            if unit>=128:raise ValueError('enemy Djinn unsupported')
            integer(effect,0,255,'explicit resolved Djinn effect')
        elif effect is not None:raise ValueError('non-Djinn effect must be null')
        final=priority+(bonus if command==djinn and effect in guard_effects else 0)
        rows.append(dict(input_index=i,**a,sorted_priority=final,**({'resolved_djinn':resolved} if source_mode else {})))
    return dict(status='static_pass',scope='ordinary nonboss sort only; gathered order supplied; '+('Djinn effects resolved from shared source inventory; ' if source_mode else 'explicit resolved Djinn effects supplied; ')+'no special hooks or native execution',
                order=sorted(rows,key=lambda a:-a['sorted_priority']),sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROUND,PARTY,SESSION,UNIT)+((DJINN,DJINN_RUNTIME,ABILITY,IDS,DJINN_IDS) if source_mode else ())})
