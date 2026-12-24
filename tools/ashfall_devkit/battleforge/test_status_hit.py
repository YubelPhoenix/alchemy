import ctypes as C
import random, subprocess
import pytest
import status_hit as s

def contract(**kw):
    return dict(schema=1,mode='ordinary_effect_roll',effect='VENOM',distance=0,caster_level=5,target_level=2,weak_effects=['NONE']*4,target=dict.fromkeys(s.FIELDS,0)|{'hp':100,'luck':10},seed=0)|kw

def test_original_function(tmp_path):
    ids,_,_=s.policy();raw=s.CALC.read_text()
    pre='#include <stdint.h>\ntypedef int32_t s32;typedef uint32_t u32;typedef uint8_t u8;typedef int8_t s8;\n#define CLASS_NONE 0\n#define IS_LEARNING_BOSS(u) ((u)->classId==0&&(u)->hpMax>=BOSS_LEARN_HP)\n#define BOSS_WARY(u) ((u)->wary)\n'+f'#define BOSS_HP_MIN {s.BOSS_HP_MIN}\n#define BOSS_LEARN_HP {s.BOSS_LEARN_HP}\n'+''.join(f'#define ABILITY_EFFECT_{k} {v}\n' for k,v in ids.items())
    pre+='struct Unit {int hp;u8 luck; s8 poison;u8 delusion,confusion,charm,stun,sleep,psySeal,grimReaper,haunt,classId,id;int hpMax;u8 wary;};\nstruct EnemyDefinition {u8 weakEffects[4];}; struct ClassDefinition {u8 weakEffects[4];};\nstatic struct Unit unit; static struct EnemyDefinition enemy; static struct ClassDefinition cls; static int cl,tl; u32 gBattleRandomSeed;\nstruct Unit *Unit_Get(int id){return &unit;} int Unit_GetElementLevel(int id,int cat){return id?tl:cl;} void *Enemy_GetDefinition(int id){return &enemy;} struct ClassDefinition *Class_GetDefinition(int id){return &cls;}\n'
    pre+='\n'.join(s.function(raw,n) for n in s.PINNED)
    pre+='\nint oracle(int effect,int scale,int caster,int target,int klass,int *state,int *weak,u32 seed,u32 *after){cl=caster;tl=target;gBattleRandomSeed=seed;'+''.join(f'unit.{k}=state[{i}];' for i,k in enumerate(s.FIELDS))+'for(int i=0;i<4;i++){enemy.weakEffects[i]=cls.weakEffects[i]=weak[i];}int hit=Battle_RollEffectSuccess(0,1,0,effect,scale);*after=gBattleRandomSeed;return hit;}\n'
    src=tmp_path/'hit.c';src.write_text(pre);lib=tmp_path/'hit.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(src),'-o',str(lib)],check=True)
    f=C.CDLL(str(lib)).oracle;f.argtypes=[C.c_int]*5+[C.POINTER(C.c_int)]*2+[C.c_uint32,C.POINTER(C.c_uint32)];f.restype=C.c_int
    rng=random.Random(465);scale=s.policy()[2]
    for effect in ids:
        for i in range(96):
            v={k:rng.randrange(m+1) if i%4 else 0 for k,m in s.FIELDS.items()};v['hp']=0 if i%3==0 else 100;v['classId']=0 if i%2 else 5
            weak=['NONE']*4;weak[i%4]=effect
            c=contract(effect=effect,distance=i%6,caster_level=rng.randrange(16),target_level=rng.randrange(16),weak_effects=weak,target=v,seed=rng.getrandbits(32))
            model=s.review(c);after=C.c_uint32();hit=f(ids[effect],scale[c['distance']],c['caster_level'],c['target_level'],i%2,(C.c_int*len(v))(*v.values()),(C.c_int*4)(*(ids[k] for k in weak)),c['seed'],C.byref(after))
            assert (bool(hit),after.value)==(model['hit'],model['seed_after'])

def test_refusal_does_not_consume_seed():
    for effect in ('CURE_POISON','RESTORE','CURE_ALL','REVIVE'):
        r=s.review(contract(effect=effect));assert not r['hit'] and r['rng_calls']==0 and r['seed_after']==0

def test_fourth_weakness_ignored_and_negative_truncation():
    c=contract(weak_effects=['NONE']*3+['VENOM'],distance=1,caster_level=0,target_level=15,target=dict.fromkeys(s.FIELDS,0)|{'luck':99,'hp':100});r=s.review(c);assert r['score']==-137 and r['threshold']==-82
    assert s.review(c|{'weak_effects':['VENOM']+['NONE']*3})['score']==-112

@pytest.mark.parametrize('bad',[{'seed':-1},{'distance':6},{'weak_effects':[]},{'mode':'special'},{'target':{}},{'effect':'UNDEFINED'}])
def test_reject(bad):
    with pytest.raises(ValueError):s.review(contract(**bad))


def test_vengeance_excluded_from_ordinary_status_model():
    ids, _, _ = s.policy()
    assert len(ids) == 70
    assert 'VENGEANCE' not in ids
    with pytest.raises(ValueError, match='special turn multiplier'):
        s.review(contract(effect='VENGEANCE'))


def test_a_boss_is_never_felled_or_cursed_at_once_and_learns():
    boss=dict.fromkeys(s.FIELDS,0)|{'hp':100,'hpMax':s.BOSS_HP_MIN}
    for effect in ('CURSE','INSTANT_DEATH'):assert s.review(contract(effect=effect,target=boss))['rng_calls']==0
    assert s.review(contract(effect='SLEEP',target=boss))['rng_calls']==1 and s.review(contract(effect='SLEEP',target=boss|{'wary':1}))['rng_calls']==0
    assert s.review(contract(effect='CURSE',target=boss|{'classId':3}))['rng_calls']==1
