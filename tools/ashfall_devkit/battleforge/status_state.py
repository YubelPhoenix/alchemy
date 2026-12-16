"""Source-backed ordinary round-end status counter replay.
Explicit Random16 stream; no guessed RNG, damage, status application or combat hooks.
"""
import hashlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
END=ROOT/'games/tbs/src/battle/battle/turn_end.c'
UNIT=ROOT/'games/tbs/include/battle/battle_unit.h'
# The order is checked against Battle_ProcessRoundEnd, not inferred from UI order.
FIELDS=('agility','attack','defense','resistance','delusion','confusion','charm','stun','sleep','psySeal','regenerate','reflect')
FUNCS=('BattleUnit_TickAgilityStage','BattleUnit_TickAttackStage','BattleUnit_TickDefenseStage','BattleUnit_TickResistanceStage','BattleUnit_TickDelusion','BattleUnit_TickConfusion','BattleUnit_TickCharm','BattleUnit_TickStun','BattleUnit_TickSleep','Battle_AdvanceCounterAndCheckChance','BattleUnit_TickRegenerate','BattleUnit_TickReflect')
STATS=FIELDS[:4]

def integer(v,lo,hi):
    if type(v) is not int or not lo<=v<=hi:raise ValueError(f'expected integer {lo}..{hi}')
    return v

def policy():
    raw=END.read_text(); body=raw[raw.index('// Each counter that ends'):raw.index('/// Ends one unit')]
    actual=re.findall(r'if \((Battle\w+)\(unitId\) != 0\)',body)
    if actual!=list(FUNCS):raise ValueError('native round-end order changed')
    macro={field:int(bias) for _,field,bias in re.findall(r'DEFINE_TICK_STATUS\((BattleUnit_\w+), (\w+), (\d+)\)',raw)}
    for key in ('delusion','charm','stun','sleep'):
        if key not in macro:raise ValueError('native status rule missing')
    confusion=re.search(r'BattleUnit_RollCounterEarlyEnd\(unitId, \(u8\)unit->confusion, (\d+)\)',raw)
    attack=re.search(r'BattleUnit_RollCounterEarlyEnd\(unitId, unit->attackTurns, (\d+)\)',raw)
    mod=re.search(r'BattleUnit_RollCounterEarlyEnd\(unitId, state->counter, (\d+)\)',raw)
    seal=re.search(r'BattleUnit_RollCounterEarlyEnd\(unitId, unit->psySeal, (0x[0-9A-Fa-f]+)\)',raw)
    if not all((confusion,attack,mod,seal)) or '((unit->luck * 3 - turns * 5) + bias) * 0x28f' not in raw or 'if (turns <= 5)' not in raw:raise ValueError('native counter arithmetic changed')
    return {**macro,'confusion':int(confusion[1]),'attack':int(attack[1]),'defense':int(mod[1]),'resistance':int(mod[1]),'psySeal':int(seal[1],16)}

def review(c):
    if set(c)!={'schema','mode','luck','counters','rolls'} or c['schema']!=1 or c['mode']!='ordinary_round_end_counters':raise ValueError('explicit ordinary round-end counter contract required')
    luck=integer(c['luck'],0,99); before=c['counters'];rolls=c['rolls'];bias=policy()
    if not isinstance(before,dict) or set(before)!=set(FIELDS):raise ValueError('all 12 counter families required')
    if not isinstance(rolls,list) or len(rolls)>12:raise ValueError('explicit Random16 stream required')
    for roll in rolls:integer(roll,0,65535)
    state={};events=[];used=0
    for k in FIELDS:
        v=before[k]
        if k in STATS:
            if not isinstance(v,dict) or set(v)!={'turns','stage'}:raise ValueError('stat modifier requires turns and stage')
            integer(v['turns'],0,7);integer(v['stage'],-4,8 if k=='agility' else 4);state[k]=dict(v)
        else:state[k]=integer(v,0,255 if k=='psySeal' else 7)
    def early(k,turns):
        nonlocal used
        if turns>5:return False,None
        if used==len(rolls):raise ValueError(f'missing Random16 for {k}')
        roll=rolls[used];used+=1;threshold=(luck*3-turns*5+bias[k])*0x28f
        return threshold>=roll,dict(roll=roll,threshold=threshold)
    for k in FIELDS:
        v=state[k];old=dict(v) if isinstance(v,dict) else v;roll_info=None;ended=False
        if k in STATS:
            if v['turns']:
                v['turns']-=1;ended=v['turns']==0
                if not ended and k!='agility' and v['stage']<0:ended,roll_info=early(k,v['turns'])
                if ended:v['turns']=v['stage']=0
        elif k=='psySeal':
            if v:
                if v>7:v-=8
                if v&7:v-=1
                ended=v==0
                if not ended and v<=7:ended,roll_info=early(k,v)
                state[k]=0 if ended else v
        elif v:
            v-=1;ended=v==0
            if not ended and k not in ('regenerate','reflect'):ended,roll_info=early(k,v)
            state[k]=0 if ended else v
        events.append(dict(counter=k,before=old,after=state[k],ended=ended,random=roll_info))
    if used!=len(rolls):raise ValueError('unused Random16 values; stream must match actual calls')
    return dict(status='static_pass',scope='single unit round-end counter decrement/early-end only; explicit ordered rolls; no regeneration healing, status application, unit selection, or special hooks',after=state,ended=[e['counter'] for e in events if e['ended']],rng_calls=used,events=events,sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (END,UNIT)})
