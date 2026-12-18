"""Replay the successful-effect mutation subset of target_exec.c.
The caller supplies an already resolved successful effect; this does not roll
eligibility, damage, immunity, target selection or special hooks.
"""
import hashlib,re
from status_state import ROOT, UNIT, integer
TARGET=ROOT/'games/tbs/src/battle/battle/target_exec.c'
FIELDS={'poison':2,'delusion':7,'confusion':7,'charm':7,'stun':7,'sleep':7,'psySeal':255,'regenerate':7,'reflect':7,'haunt':1,'grimReaper':7}
# Map each effect to the exact source assignments it is expected to contain.
EFFECTS={'CURE_POISON':('poison','0'),'POISON':('poison','POISON_NORMAL'),'VENOM':('poison','POISON_VENOM'),'DELUSION':('delusion','STATUS_TURNS'),'CONFUSION':('confusion','STATUS_TURNS'),'CHARM':('charm','STATUS_TURNS'),'STUN':('stun','STATUS_TURNS'),'SLEEP':('sleep','STATUS_TURNS'),'SEAL':('psySeal','PSY_SEAL_BIND'),'SEAL_2_TURNS':('psySeal','PSY_SEAL_LUFF'),'REGENERATE':('regenerate','STATUS_TURNS'),'REFLECT':('reflect','STATUS_TURNS'),'HAUNT':('haunt','1'),'CURSE':('grimReaper','CURSE_TURNS')}

def cases():
    raw=TARGET.read_text(); constants={}
    for key in ('STATUS_TURNS','PSY_SEAL_BIND','PSY_SEAL_LUFF','CURSE_TURNS','POISON_NORMAL','POISON_VENOM'):
        text=UNIT.read_text() if key.startswith('POISON_') else raw
        m=re.search(r'^#define '+key+r' (\d+)\s*$',text,re.M)
        if not m:raise ValueError('missing native constant '+key)
        constants[key]=int(m[1])
    result={}
    for effect,(field,value) in EFFECTS.items():
        matches=re.findall(r'case ABILITY_EFFECT_'+effect+r':[^\n]*\n(.*?)(?=\n    case |\n    //|\n  \})',raw,re.S)
        op='|=' if effect.startswith('SEAL') else '='
        found=[m for m in matches if f'target->{field} {op} {value};' in m]
        if len(found)!=1:raise ValueError('ambiguous native effect '+effect)
        result[effect]=found[0]
    for key,required in {'POISON':['if (target->poison != 0)'],'VENOM':['if (target->poison > POISON_NORMAL)'],'CURSE':['if (target->grimReaper == 0)','if (target->grimReaper <= 1)','target->grimReaper -= 1;']}.items():
        if not all(x in result[key] for x in required):raise ValueError('native branch changed '+key)
    return constants,result

def review(contract):
    if set(contract)!={'schema','mode','effect','state'} or contract['schema']!=1 or contract['mode']!='resolved_successful_status':raise ValueError('explicit resolved-success contract required')
    effect=contract['effect']; before=contract['state']
    if effect not in EFFECTS or not isinstance(before,dict) or set(before)!=set(FIELDS):raise ValueError('unsupported effect or incomplete state')
    for field,maxval in FIELDS.items():integer(before[field],0,maxval)
    constants,_=cases(); field,value=EFFECTS[effect]; value=constants[value] if value in constants else int(value)
    after=dict(before)
    if effect=='POISON' and before[field]!=0:pass
    elif effect=='VENOM' and before[field]>constants['POISON_NORMAL']:pass
    elif effect.startswith('SEAL'):after[field]|=value
    elif effect=='CURSE' and before[field]!=0:after[field]=max(1,before[field]-1)
    else:after[field]=value
    return dict(status='static_pass',scope='conditional successful effect mutation only; not hit chance, damage, RNG or native execution',effect=effect,before=before,after=after,sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (TARGET,UNIT)})
