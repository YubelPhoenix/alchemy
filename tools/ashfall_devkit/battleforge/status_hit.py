"""Source-bound replay of ordinary Battle_RollEffectSuccess, not target selection or damage.
The seed is the battle RNG immediately before the call, not the general RNG.
Caller supplies resolved whole element levels and the target's four weakness slots.
"""
import hashlib,re
from status_state import ROOT, UNIT, integer
CALC=ROOT/'games/tbs/src/game/game/battle_calc.c'
RANGE=ROOT/'games/tbs/src/battle/battle_calc.s'
FIELDS={'hp':9999,'luck':99,'poison':2,'delusion':7,'confusion':7,'charm':7,'stun':7,'sleep':7,'psySeal':255,'grimReaper':7,'haunt':1,'hpMax':16000,'wary':7,'classId':250}
# Ashfall's own rules for a boss (an enemy, so class 0, of so many HP): no knockout or curse at all, and while it is wary nothing that holds it.
BOSS_HP_MIN,BOSS_LEARN_HP=(int(re.search(r'#define '+k+r'\s+(\d+)',(ROOT/f).read_text())[1]) for k,f in (('BOSS_HP_MIN','games/tbs/src/game/game/battle_calc.c'),('BOSS_LEARN_HP','games/tbs/include/battle/battle_unit.h')))
HOLDS=('SLEEP','STUN','CHARM','CONFUSION','SEAL','SEAL_2_TURNS','GROUND')
RESTORE=('delusion','confusion','charm','stun','sleep','psySeal','grimReaper')
CURE_ALL=('poison',*RESTORE,'haunt')

def function(raw,name):
    start=re.search(r'^(?:s32|u32) '+name+r'\(',raw,re.M).start()
    end=raw.index('\n}',start)+2 if '\n}' in raw[start:] else len(raw)
    if name=='Battle_RandomPercent':end=raw.index('}',start)+1
    return raw[start:end]

def policy():
    text=CALC.read_text(); enum=UNIT.read_text().split('enum AbilityEffect {',1)[1].split('};',1)[0]
    ids={k:int(v) for k,v in re.findall(r'ABILITY_EFFECT_(\w+)\s*=\s*(\d+)',enum)}
    # Vengeance is a separate turn-planner multiplier, not a status roll.
    # Recognize its exact reserved ID without silently admitting future effects.
    if ids.pop('VENGEANCE', None) != 89 or sorted(ids.values()) != list(range(70)):
        raise ValueError('native effect enum changed')
    base=function(text,'Battle_GetEffectBaseSuccessRate'); rates={};pending=[]
    for line in base.splitlines():
        match=re.search(r'case ABILITY_EFFECT_(\w+) - 8:',line)
        if match:pending.append(match[1])
        match=re.search(r'return (\d+);',line)
        fixed=re.search(r'fixedChance = (\d+);',line)
        if match or fixed:
            rate=int(match[1]) if match else -int(fixed[1]); rates.update({k:rate for k in pending});pending=[]
    if pending or 'fixedChance = 100;' not in base:raise ValueError('native base-rate switch changed')
    falloff=list(map(int,re.search(r'gRangeFalloff_EffectChance:\s*\.byte ([\d, ]+)',RANGE.read_text())[1].split(',')))
    if len(falloff)!=6 or not all(0<=n<=100 for n in falloff):raise ValueError('native range falloff changed')
    # Fail closed on changes to the complete function bodies, not just selected expressions.
    for name,digest in PINNED.items():
        if hashlib.sha256(function(text,name).encode()).hexdigest()!=digest:raise ValueError('review changed native function '+name)
    return ids,rates,falloff

PINNED={'Battle_Random': '178093e2692d1466a07b273ed90edebc99e487b39c1f30eca792f0962f7ed487', 'Battle_RandomPercent': '6a7b435aac0071b830799dec83a4f34e8810665884f1363e264fb2581147b2a5', 'Battle_GetEffectBaseSuccessRate': '8e3e616ff000c97dff1470a55f9c9a150992e5c30d09cd5c09deb2932d95894f', 'BattleAbility_IsWeakToEffect': 'caeb14b46ddbbf16f4c155878b082e7b623d120c6c5b76bf17787c9796c6c22d', 'Battle_IsReviveEffect': '98921b3fefba7fb94cd2d0284c2842ac3d6a1e6cd7ef22f4f3de45ecdad023f5', 'Battle_RollEffectSuccess': '6a0d3c1893e7a914d5df0b39b5b4e1b15e02a562f842843da3851c453e389b2c'}

def review(c):
    if set(c)!={'schema','mode','effect','distance','caster_level','target_level','weak_effects','target','seed'} or c['schema']!=1 or c['mode']!='ordinary_effect_roll':raise ValueError('explicit ordinary effect-roll contract required')
    ids,rates,falloff=policy();effect=c['effect'];target=c['target'];weak=c['weak_effects']
    if effect == 'VENGEANCE':
        raise ValueError('Vengeance uses a special turn multiplier, not an ordinary effect roll')
    if effect not in ids or not isinstance(target,dict) or set(target)!=set(FIELDS):raise ValueError('unknown effect or incomplete target')
    for k,m in FIELDS.items():integer(target[k],0,m)
    if not isinstance(weak,list) or len(weak)!=4 or any(x not in ids for x in weak):raise ValueError('four native weakness slots required')
    cl=integer(c['caster_level'],0,15);tl=integer(c['target_level'],0,15);distance=integer(c['distance'],0,5);seed=integer(c['seed'],0,0xffffffff)
    reason=None
    if effect in ('REVIVE','REVIVE_HALF','REVIVE_80') and target['hp']!=0:reason='living_target'
    elif effect=='CURE_POISON' and not target['poison']:reason='not_poisoned'
    elif effect=='RESTORE' and not any(target[k] for k in RESTORE):reason='nothing_to_restore'
    elif effect=='CURE_ALL' and not any(target[k] for k in CURE_ALL):reason='nothing_to_cure'
    elif effect=='CURSE' and target['grimReaper']==1:reason='curse_at_one'
    elif target['classId']==0 and target['hpMax']>=BOSS_HP_MIN and effect in ('CURSE','INSTANT_DEATH'):reason='boss_never_falls_at_once'
    elif target['classId']==0 and target['hpMax']>=BOSS_LEARN_HP and target['wary'] and effect in HOLDS:reason='boss_is_wary'
    base=rates.get(effect,-100);score=base+3*(cl-tl-(target['luck']>>1))+25*(effect in weak[:3]) if base>0 else -base
    n=score*falloff[distance]; threshold=(abs(n)//100)*(1 if n>=0 else -1)
    rolls=[];hit=False
    if reason is None:
        for _ in range(3 if effect=='SEAL_2_TURNS' else 1):
            seed=(seed*0x41c64e6d+0x3039)&0xffffffff
            percent=(((seed>>8)&0xffff)*100)>>16
            rolls.append(dict(seed=seed,percent=percent));hit=threshold>=percent
            if hit:break
    return dict(status='static_pass',scope='ordinary native effect roll only; no target selection, pre-rolled turn override, damage, post-hit mutation or special hooks',effect=effect,base=base,score=score,range_scale=falloff[distance],threshold=threshold,reason=reason,hit=hit,rng_calls=len(rolls),rolls=rolls,seed_after=seed,sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (CALC,UNIT,RANGE)})
