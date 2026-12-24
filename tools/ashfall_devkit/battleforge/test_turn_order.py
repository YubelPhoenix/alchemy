import ctypes as C
import random
import subprocess
import pytest
import turn_order as t


def contract(actions):return dict(schema=1,mode='ordinary_nonboss',actions=actions)
def action(unit,priority,command=0,effect=None):return dict(unit=unit,priority=priority,command=command,djinn_effect=effect)


def test_guard_and_stable_order():
    rows=[action(0,100),action(128,100),action(1,1,5,46),action(2,100,5,10)]
    assert [r['input_index'] for r in t.review(contract(rows))['order']]==[2,0,1,3]
    assert t.party_priority(999,65535)==1061 and t.party_priority(999,65535,True)==530
    assert t.enemy_priority(999,True)==499
    with pytest.raises(ValueError):t.review(dict(schema=1,mode='ash_jenna',actions=rows))
    with pytest.raises(ValueError):t.review(contract([action(0,100,5)]))


def test_original_c_ordinary_sort(tmp_path):
    # Extract the actual priority and stable sort loop. Stub the already-resolved
    # Djinn effect lookup only; no boss or battle execution modeled here.
    raw=t.ROUND.read_text(); body=raw[raw.index('  for (actionIndex = 0; actionIndex < count; actionIndex++) {\n    struct BattleAction *entry',raw.index('void BattleTurnOrder_Sort')):raw.index('  // A rush: Ash Jenna moves up')]
    pre='''#include <string.h>
typedef int s32;typedef short s16;typedef unsigned short u16;
struct BattleAction {s16 unitId;u16 slot;u16 priority;s16 command,parameter,target,range,unused;};
struct AbilityDefinition {int effect;};
static struct AbilityDefinition definition;
static void Unit_GetFar(int n){(void)n;}
static int Djinn_GetAbilityIdFar(int g,int n){(void)g;return n;}
static struct AbilityDefinition* Ability_Get(int n){definition.effect=n;return &definition;}
#define Iwram_CopyWords(a,b,c) memcpy(a,b,c)
'''
    for p,n in [(t.ROUND,'DJINN_FIRST_PRIORITY'),(t.SESSION,'COMMAND_DJINN')]+[(t.UNIT,'ABILITY_EFFECT_'+n) for n in ('DEFEND','TOTAL_DEFENSE','GROUND')]:pre+=f'#define {n} {t.constant(p,n)}\n'
    c=tmp_path/'sort.c';c.write_text(pre+'void sort(struct BattleAction *entries,s32 count){s32 actionIndex,sortIndex,swapCount;\n'+body+'}\n');so=tmp_path/'sort.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(c),'-o',str(so)],check=True)
    class Entry(C.Structure):_fields_=[('unitId',C.c_int16),('slot',C.c_uint16),('priority',C.c_uint16),('command',C.c_int16),('parameter',C.c_int16),('target',C.c_int16),('range',C.c_int16),('unused',C.c_int16)]
    f=C.CDLL(str(so)).sort;f.argtypes=[C.POINTER(Entry),C.c_int];f.restype=None
    rng=random.Random(428)
    for _ in range(500):
        rows=[action(rng.randrange(4),rng.randrange(1062),5,e) if (e:=rng.choice([None,10,46,47,53])) is not None else action(rng.choice([0,1,128,129]),rng.randrange(1062)) for i in range(rng.randrange(1,19))]
        native=(Entry*len(rows))(*(Entry(a['unit'],i,a['priority'],a['command'],a['djinn_effect'] or 0,0,0,0) for i,a in enumerate(rows)));f(native,len(rows))
        assert [(a.slot,a.priority) for a in native]==[(a['input_index'],a['sorted_priority']) for a in t.review(contract(rows))['order']]


def test_source_resolves_current_ashfall_djinn_not_vanilla_names():
    rows=[dict(unit=0,priority=1,command=5,djinn_id=0),dict(unit=1,priority=100,command=5,djinn_id=1),dict(unit=128,priority=150,command=0,djinn_id=None),dict(unit=2,priority=2,command=5,djinn_id=41)]
    report=t.review(dict(schema=2,mode='ordinary_nonboss',actions=rows))
    assert [r['input_index'] for r in report['order']]==[3,0,2,1]
    assert report['order'][0]['resolved_djinn']['name']=='Kiln'
    assert report['order'][1]['resolved_djinn']['name']=='Mire'
    rows[0]['djinn_id']=10
    with pytest.raises(ValueError):t.review(dict(schema=2,mode='ordinary_nonboss',actions=rows))
