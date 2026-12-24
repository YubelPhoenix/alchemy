import ctypes as C
import random,subprocess
import pytest
import summon_state as s

def contract(**kw):
    return dict(schema=1,mode='ordinary_party_dispatch',summon=4,formation=[0,1],held=[4,0,0,0],recovery=[dict(unit=0,element=0,index=0,turns=3),dict(unit=1,element=0,index=1,turns=-1),dict(unit=0,element=0,index=2,turns=-1),dict(unit=2,element=0,index=3,turns=-1)],target_ok=True,battle_continues=True,boost=[0,0,0,0])|kw

def test_dispatch_recovery():
    r=s.review(contract());assert r['standby']==[2,0,0,0] and r['result']=='ready';assert [e['index'] for e in r['consumed']]==[1,2];assert [e['turns'] for e in r['after_recovery']]==[3,2,4,-1];assert r['boost']==[2,0,0,0]
    assert s.review(contract(summon=12))['result']=='insufficient_standby'
    assert s.review(contract(target_ok=False))['result']=='target_reported'
    assert s.review(contract(battle_continues=False))['boost']==[0,0,0,0]
    assert s.review(contract(boost=[4,0,0,0]))['boost']==[4,0,0,0]
    with pytest.raises(ValueError):s.review(contract(held=[1,0,0,0]))
    with pytest.raises(ValueError):s.review(contract(formation=[0,0]))

def test_original_c_dispatch_and_recovery(tmp_path):
    raw=s.TURN.read_text();start=raw.index('    for (index = 0; index != list->count; index++) {',raw.index('// Mark the standby Djinn'));end=raw.index('\n  } break;',start);dispatch=raw[start:end]
    raw=s.END.read_text();start=raw.index('    for (;;) {',raw.index('// The Djinn a summon used'));end=raw.index('\n  }\n  if (battleContinues',start);recover=raw[start:end]
    pre='''#include <stdint.h>
typedef int s32;typedef uint8_t u8;typedef int8_t s8;
#define DJINN_RECOVERY_AFTER_BATTLE -1
#define DJINN_RECOVERY_SUMMONED -2
struct DjinnRecoveryEntry {u8 element,index,unitId;s8 turns;};
struct DjinnRecoveryList {struct DjinnRecoveryEntry entries[64];s32 count;};
static unsigned listed;static int BattleUnit_IsListed(int id){return (listed>>id)&1;}
'''
    p=tmp_path/'summon.c';p.write_text(pre+'void dispatch(struct DjinnRecoveryList *list,u8 *counts,unsigned mask){int index;listed=mask;\n'+dispatch+'}\nvoid recover(struct DjinnRecoveryList *pending,u8 *counts){int i,holderId,recoveryTurn;\n'+recover+'}\n');so=tmp_path/'summon.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(p),'-o',str(so)],check=True);lib=C.CDLL(str(so))
    class Entry(C.Structure):_fields_=[('element',C.c_uint8),('index',C.c_uint8),('unitId',C.c_uint8),('turns',C.c_int8)]
    class List(C.Structure):_fields_=[('entries',Entry*64),('count',C.c_int)]
    lib.dispatch.argtypes=[C.POINTER(List),C.POINTER(C.c_uint8),C.c_uint];lib.recover.argtypes=[C.POINTER(List),C.POINTER(C.c_uint8)]
    rng=random.Random(437)
    for i in range(512):
        es=[dict(unit=rng.randrange(4),element=j%4,index=j//4,turns=rng.choice([-1,-1,1,2,3,4])) for j in range(rng.randrange(1,29))];formation=[0,1,2];held=[sum(e['element']==k for e in es) for k in range(4)]
        r=s.review(contract(summon=i%16,formation=formation,held=held,recovery=es));n=List();n.count=len(es)
        for j,e in enumerate(es):n.entries[j]=Entry(e['element'],e['index'],e['unit'],e['turns'])
        if r['result']=='ready':lib.dispatch(C.byref(n),(C.c_uint8*4)(*r['required']),7)
        assert [x.turns for x in n.entries[:n.count]]==[e['turns'] for e in r['after_dispatch']]
        used=(C.c_uint8*4)();lib.recover(C.byref(n),used)
        assert list(used)==r['used'];assert [x.turns for x in n.entries[:n.count]]==[e['turns'] for e in r['after_recovery']]


def test_ashfall_djinn_names():
    assert s.djinn_names()[:7]==['Mire','Blight','Wither','Shard','Briar','Grave','Barrow']
    assert s.named_entries([dict(element=0,index=0),dict(element=0,index=1),dict(element=0,index=7),dict(element=0,index=63)])==[dict(element=0,index=0,name='Mire'),dict(element=0,index=1,name='Blight'),dict(element=0,index=7,name='Cairn'),dict(element=0,index=63,name=None)]
    assert [e['name'] for e in s.review(contract())['consumed_named']]==['Blight','Wither']


def test_native_menu_order():
    assert s.menu_order(0xffff,[1,0,0,0])[0]==0
    assert s.menu_order(0xffff,[2,0,0,0])[:2]==[4,0]
    assert len(s.menu_order(0xffff,[0,0,0,0]))==16
    assert s.menu_order(0,[4,4,4,4])==[]
