import ctypes as C
import random,re,subprocess
import pytest
import item_consumption as m


def action(u,k,p):return dict(unit=u,kind=k,parameter=p,target=384,range=1)

def contract(bag,slot=0,actions=None):
    return dict(schema=1,mode='executed_consumed_item',unit=0,slot=slot,inventory=bag+[0]*(15-len(bag)),actions=actions if actions is not None else [action(0,2,slot)])


def test_last_and_stack():
    queue=[action(0,2,1),action(0,2,1),action(0,2,2),action(1,2,2),action(0,1,2),action(0,2,-1)]
    c=contract([0xb4,0xe3,0xbd],1,queue)
    r=m.review(c);assert r['inventory_after']==[0xb4,0xbd]+[0]*13
    assert [a['parameter'] for a in r['actions_after']]==[-1,-1,1,2,2,-1]
    assert r['ability']==268 and r['result']=='last_removed'
    c['inventory'][1]|=0x800;r=m.review(c);assert r['inventory_after'][1]==0xe3 and r['actions_after']==queue

@pytest.mark.parametrize('bad',[{'slot':15},{'mode':'queued_only'},{'inventory':[0]*15},{'inventory':[0x4e3]+[0]*14},{'inventory':[1]+[0]*14},{'actions':[]},{'schema':2}])
def test_reject_unsupported(bad):
    with pytest.raises(ValueError):m.review(contract([0xe3])|bad)


def test_native_c_parity(tmp_path):
    # Compile original inventory compaction/removal and original staging queue
    # loop, with a tiny fixture struct and no-op stat recalc. No rewritten math.
    raw=m.STAGING.read_text();loop=raw[raw.index('if (result == INVENTORY_REMOVE_LAST)',raw.index('// Spend the item')):raw.index('} else if (item->useType == ITEM_USE_MAY_BREAK)',raw.index('// Spend the item'))].rstrip()
    compact=re.search(r'static inline void Inventory_CompactSlots\(.*?\n\}',m.COMPACT.read_text(),re.S)[0]
    remove=m.function(m.INV.read_text(),'Inventory_Remove')
    pre='''#include <stdint.h>\ntypedef int32_t s32;typedef uint32_t u32;typedef uint16_t u16;typedef int16_t s16;
#define INVENTORY_SLOTS 15
#define INVENTORY_QUANTITY_MASK 0xf800
#define INVENTORY_QUANTITY_STEP 0x800
#define INVENTORY_REMOVE_EMPTY_SLOT -1
#define INVENTORY_REMOVE_ONE 1
#define INVENTORY_REMOVE_LAST 2
#define COMMAND_ITEM 2
#define BATTLE_ACTION_CAPACITY 20
struct Unit {u16 inventory[15];}; struct Unit unit;
struct Unit *Unit_Get(int i){return &unit;} void Unit_Calculate(int i){}
struct BattleAction {int unitId,command,parameter;}; struct BattleWork {struct BattleAction actions[20];}; struct BattleWork battle; struct BattleWork *gBattleWork=&battle;
'''
    code=pre+compact+'\n'+remove+'''\nvoid run(u16 *bag, struct BattleAction *actions, int slot){
for(int i=0;i<15;i++)unit.inventory[i]=bag[i]; for(int i=0;i<20;i++)battle.actions[i]=actions[i];
struct BattleAction choice={0,2,slot},*selection=&choice; int result=Inventory_Remove(0,slot), index=slot;
'''+loop+'\nfor(int i=0;i<15;i++)bag[i]=unit.inventory[i]; for(int i=0;i<20;i++)actions[i]=battle.actions[i];\n}\n'
    src=tmp_path/'item.c';src.write_text(code);lib=tmp_path/'item.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(src),'-o',str(lib)],check=True)
    class A(C.Structure):_fields_=[('unit',C.c_int),('kind',C.c_int),('parameter',C.c_int)]
    f=C.CDLL(str(lib)).run;f.argtypes=[C.POINTER(C.c_uint16),C.POINTER(A),C.c_int]
    rng=random.Random(472)
    for _ in range(500):
        n=rng.randrange(1,16);slot=rng.randrange(n);bag=[rng.choice([0xb4,0xbd,0x219,0x41a]) for _ in range(n)];bag[slot]=0xe3|(rng.randrange(30)<<11)
        q=[action(rng.randrange(2),rng.randrange(3),rng.randrange(-1,15)) for _ in range(19)]+[action(0,2,slot)]
        c=contract(bag,slot,q);native=(C.c_uint16*15)(*c['inventory']);queue=(A*20)(*[A(x['unit'],x['kind'],x['parameter']) for x in q]);f(native,queue,slot);r=m.review(c)
        assert list(native)==r['inventory_after']
        assert [(a.unit,a.kind,a.parameter) for a in queue]==[(a['unit'],a['kind'],a['parameter']) for a in r['actions_after']]
