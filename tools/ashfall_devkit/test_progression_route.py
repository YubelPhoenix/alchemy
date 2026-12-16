import copy
import pytest
import progressionforge as pf
from tools.ashfall_devkit.progression_route import route, pin_inventory_rules
import forge_review as fr

@pytest.fixture(scope='module')
def data():
    return pf.load()

def entry(item,quantity=1,equipped=False):
    return dict(item=item,quantity=quantity,equipped=equipped)

def stage(steps,checks=None,id='first',requires=None):
    return dict(id=id,requires=requires or [],steps=steps,checkpoints=checks or [])

def plan(stages,bag=None,other=None,coins=2250):
    init={'Isaac':dict(xp=258229,bag=bag or [])}
    if other is not None: init['Mia']=dict(xp=282055,bag=other)
    return dict(name='diagnostic',roster=list(init),coins=coins,initial=init,stages=stages)

def grant(data,item=260,expect='received'):
    r=next(r for r in data['references'] if r['kind']=='item_grant_reference' and r['id']==item)
    return dict(grant=dict(source=r['source'],line=r['line'],item=item),expect=expect)

def buy(qty=1,recipient='Isaac'):
    return dict(shop=38,item=181,quantity=qty,recipient=recipient)

def full(): return [entry(181)]+[entry(1) for _ in range(14)]

def test_source_policy(data):
    inputs={}; pin_inventory_rules(pf.GAME,inputs); assert len(inputs)==6

def test_survivor_xp(data):
    r=route(data,plan([stage([dict(enemy=178,count=1,survivors=['Isaac'])])],other=[]))
    assert r['final']['levels']=={'Isaac':36,'Mia':35} and r['final']['coins']==4500

def test_full_stack_with_free_slot_rejects_purchase(data):
    r=route(data,plan([stage([buy(2)])],bag=[entry(181,29)]))
    assert r['problems'] and r['final']==r['initial']

def test_full_bag_can_extend_stack(data):
    r=route(data,plan([stage([buy(2)])],bag=full()))
    assert not r['problems'] and r['final']['bags']['Isaac'][0]['quantity']==3
    assert r['final']['free_slots']['Isaac']==0 and r['final']['coins']==1850

def test_grant_retries_after_consumption(data):
    r=route(data,plan([stage([grant(data,expect='full'),dict(consume='Isaac',item=181,quantity=1),grant(data),dict(equip='Isaac',item=260)])],bag=full()))
    assert not r['problems'] and r['final']['claimed_references']==1
    assert r['final']['raw_equipment']['Isaac']['defense']==3
    assert r['stages'][0]['events'][0]['outcome']=='full'

def test_party_fallback(data):
    r=route(data,plan([stage([grant(data)])],bag=full(),other=[]))
    assert r['stages'][0]['events'][0]['recipient']=='Mia'

def test_duplicate_grant(data):
    r=route(data,plan([stage([grant(data),grant(data)])]))
    assert r['problems'] and r['final']['claimed_references']==1 and len(r['final']['bags']['Isaac'])==1

def test_unindexed_grant(data):
    g=grant(data); g['grant']['line']+=1
    with pytest.raises(ValueError,match='unknown source'): route(data,plan([stage([g])]))

def test_unowned_equipment_and_dependency(data):
    r=route(data,plan([stage([dict(equip='Isaac',item=260)]),stage([buy()],id='second',requires=['first'])]))
    assert r['problems'] and 'blocked' in r['stages'][1]['errors'][0] and r['final']==r['initial']

def test_locked_equipment(data):
    r=route(data,plan([stage([dict(equip='Isaac',item=1)])],bag=[entry(11,equipped=True),entry(1)]))
    assert r['problems'] and r['final']==r['initial']

def test_equipment_replacement_keeps_other_item(data):
    r=route(data,plan([stage([dict(equip='Isaac',item=261)])],bag=[entry(260,equipped=True),entry(261)]))
    assert not r['problems'] and r['final']['bags']['Isaac']==[entry(260),entry(261,equipped=True)]
    assert r['final']['raw_equipment']['Isaac']['effects'][0]['kind']=='EQUIP_EFFECT_ADD_AGILITY'

def test_no_consumable_underflow(data):
    r=route(data,plan([stage([dict(consume='Isaac',item=181,quantity=2)])],bag=[entry(181)]))
    assert r['problems'] and r['final']==r['initial']

def test_stage_reserve(data):
    r=route(data,plan([stage([buy(2)],checks=[dict(min_coins=2000),dict(character='Isaac',item=181,min_quantity=3)])]))
    assert len(r['problems'])==2

def test_invalid_initial_stack(data):
    with pytest.raises(ValueError,match='duplicate initial stack'): route(data,plan([stage([buy()])],bag=[entry(181),entry(181)]))

def test_invalid_order(data):
    with pytest.raises(ValueError,match='prerequisite'): route(data,plan([stage([buy()],requires=['later'])]))

def test_live_adapter(data):
    p=dict(schema=2,name='route review',budgets=[],equipment=[],routes=[plan([stage([grant(data)])])])
    r=pf.review(p); assert r['status']=='static_pass' and fr.state(dict(exit_code=0,report=r),'progression')=='static_pass'
    p=copy.deepcopy(p); p['routes'][0]['stages'][0]['steps'].append(grant(data))
    r=pf.review(p); assert r['status']=='failed' and fr.state(dict(exit_code=1,report=r),'progression')=='failed'


def test_level_window_and_enemy_context(data):
    p=plan([stage([dict(enemy=178,count=1,survivors=['Isaac'])],checks=[dict(character='Isaac',min_level=34,max_level=35)])])
    r=route(data,p); assert r['problems']
    e=r['stages'][0]['events'][0]; assert e['enemy_table_level']==36 and e['party_minus_enemy_level']=={'Isaac':-1}


def sale(slot=0,qty=1):return dict(sell='Isaac',slot=slot,quantity=qty)

def test_ordinary_sale_funds_purchase(data):
    r=route(data,plan([stage([sale(qty=2),buy()])],bag=[entry(181,3)],coins=0))
    assert not r['problems'] and r['final']['coins']==100 and r['final']['bags']['Isaac']==[entry(181,2)]

def test_sale_rejects_bad_quantity(data):
    r=route(data,plan([stage([sale(qty=2)])],bag=[entry(181)]))
    assert r['problems'] and r['initial']==r['final']

def test_sale_cap_and_slot_removal(data):
    r=route(data,plan([stage([sale()])],bag=[entry(181),entry(1)],coins=999990))
    assert not r['problems'] and r['final']['coins']==999999 and r['final']['bags']['Isaac']==[entry(1)]

def test_sale_rejects_artifact(data):
    item=next(i for i in data['items'] if i['artifact_counter'] and i['price'] and 'ITEM_INDISPENSABLE' not in i['flags'])
    r=route(data,plan([stage([sale()])],bag=[entry(item['id'])]))
    assert 'artifact' in r['problems'][0] and r['initial']==r['final']

def test_sale_original_c_price(data,tmp_path):
    import ctypes as C, subprocess
    from tools.ashfall_devkit.progression_route import sale_price,flags
    src=(pf.GAME/'src/shop/shop/buy.c').read_text();body=src[src.index('s32 Shop_SalePrice(s32 inventoryEntry) {'):src.index('\n#undef SHOP_QUANTITY_NUMBER_X')]
    f=tmp_path/'price.c';f.write_text('typedef int s32;\n#define ITEM_INDISPENSABLE 8\n#define INVENTORY_BROKEN 0x200\nstruct Item { int price, flags; }; static struct Item item; static struct Item *Item_GetDirectFar(int id){return &item;}\n'+body+'\nint check(int p,int flag){item.price=p;item.flags=flag?8:0;return Shop_SalePrice(0); }\n')
    lib=tmp_path/'price.so';subprocess.run(['cc','-shared','-fPIC',str(f),'-o',str(lib)],check=True);fn=C.CDLL(str(lib)).check;fn.argtypes=[C.c_int,C.c_int];fn.restype=C.c_int
    for item in data['items']:assert sale_price(item)==fn(item['price'],'ITEM_INDISPENSABLE' in flags(item))


def test_native_inventory_checkpoint(data):
    from tools.ashfall_devkit.progression_route import native_inventory_checkpoint
    r=route(data,plan([stage([dict(shop=38,item=180,quantity=2,recipient='Isaac')])],bag=[entry(180,3)],coins=100))
    expected=r['final']; assert expected['coins']==80
    packed=[0x20b4]+[0]*14
    assert native_inventory_checkpoint(data,expected,'Isaac',80,packed)['ok']
    assert not native_inventory_checkpoint(data,expected,'Isaac',81,packed)['ok']
    for value in (0x24b4,0x22b4,0x18b4):
        q=native_inventory_checkpoint(data,expected,'Isaac',80,[value]+[0]*14);assert not q['ok'] and q['mismatched_slots']==[0]
    with pytest.raises(ValueError):native_inventory_checkpoint(data,expected,'Isaac',80,[0])


def test_native_sale_quote_arithmetic(data,tmp_path):
    import ctypes as C
    import subprocess
    from tools.ashfall_devkit.progression_route import sale_quote, flags
    raw=(pf.GAME/'src/shop/shop/buy.c').read_text(); body=raw[raw.index('s32 Shop_SalePrice('):raw.index('#undef SHOP_QUANTITY_NUMBER_X')]
    pre='#include <stdint.h>\ntypedef int32_t s32;\n#define INVENTORY_BROKEN 0x400\n#define ITEM_INDISPENSABLE 8\nstruct Item { int price, flags; }; static struct Item item; static struct Item *Item_GetDirectFar(int e){return &item;}\n'
    post='int quote(int p,int f,int e){item.price=p;item.flags=f;return Shop_SalePrice(e);}'
    src=tmp_path/'quote.c';src.write_text(pre+body+post);so=tmp_path/'quote.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(src),'-o',str(so)],check=True);f=C.CDLL(str(so)).quote;f.argtypes=[C.c_int]*3;f.restype=C.c_int
    for item in data['items'][1:]:
        for broken in (0,0x400):
            entry=item['id']|broken; q=sale_quote(data,entry,1)
            assert q['unit_price']==f(item['price'],8 if 'ITEM_INDISPENSABLE' in flags(item) else 0,entry)
    r=pf.review(dict(schema=1,mode='sale_quotes',quotes=[dict(entry=1|0x400,quantity=1)]));assert r['status']=='static_pass' and r['quotes'][0]['broken']


def test_artifact_sale_transaction(data,tmp_path):
    import ctypes as C
    import subprocess
    from tools.ashfall_devkit.progression_route import sale_transaction
    raw=(pf.GAME/'src/game/game/inventory.c').read_text();body=raw[raw.index('s32 RareItemStock_Adjust('):raw.index('/// Counts matching nonstackable items')]
    counters=','.join(str(item['artifact_counter']) for item in data['items']);pre='#include <stdint.h>\ntypedef int32_t s32;typedef uint8_t u8;\n#define INVENTORY_ITEM_ID_MASK 0x1ff\nstatic u8 gRareItemStock[128];static u8 gItem_ArtifactSlotTable[]={'+counters+'};\n';post='int stock(int item,int index,int before,int qty){gRareItemStock[index]=before;for(int i=0;i<qty;i++)Item_AdjustCounter(item,1);return gRareItemStock[index];}'
    src=tmp_path/'stock.c';src.write_text(pre+body+post);so=tmp_path/'stock.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(src),'-o',str(so)],check=True);f=C.CDLL(str(so)).stock;f.argtypes=[C.c_int]*4;f.restype=C.c_int
    count=0
    for item in data['items'][1:]:
        if not item['artifact_counter']:continue
        for before in (0,1,98,99):
            q=sale_transaction(data,item['id']|0x400,1,999998,before,True)
            if q['sold']:
                assert q['artifact_stock_after']==f(item['id']|0x400,item['artifact_counter']-1,before,1) and q['coins_after']==999999
                count+=1
            canceled=sale_transaction(data,item['id']|0x400,1,100,before,False)
            assert canceled['artifact_stock_after']==before and canceled['coins_after']==100 and canceled['entry_after']==item['id']|0x400
    assert count>0
    c=dict(entry=265|0x400,quantity=1,coins=100,stock_before=0,accept=True)
    r=pf.review(dict(schema=1,mode='sale_transactions',transactions=[c,c|{'accept':False}]))
    assert r['transactions'][0]['coins_after']==500 and r['transactions'][0]['artifact_stock_after']==1 and r['transactions'][0]['entry_after']==0
    assert r['transactions'][1]['coins_after']==100 and r['transactions'][1]['entry_after']==1289
    with pytest.raises(ValueError):sale_transaction(data,1,1,100,0,True)
    with pytest.raises(ValueError):sale_transaction(data,265,1,100,100,True)


def test_repair_transaction(data):
    from tools.ashfall_devkit.progression_route import repair_transaction
    broken=265|0x400
    a=repair_transaction(data,broken,200,True)
    assert (a['outcome'],a['entry_after'],a['coins_after'],a['cost'])==('repaired',265,0,200)
    for coins,accept,outcome in [(200,False,'cancelled'),(199,True,'refused')]:
        r=repair_transaction(data,broken,coins,accept)
        assert (r['outcome'],r['entry_after'],r['coins_after'])==(outcome,broken,coins)
    assert repair_transaction(data,265,200,True)['refusal']=='not damaged'
    assert repair_transaction(data,180|0x400,200,True)['refusal']=='cannot break'
    assert repair_transaction(data,broken|0x200,200,True)['entry_after']==265|0x200


def test_repair_cli_contract(data):
    r=pf.review(dict(schema=1,mode='repair_transactions',transactions=[dict(entry=265|0x400,coins=200,accept=True)]))
    assert r['transactions'][0]['outcome']=='repaired' and r['native_status']=='unverified'
    with pytest.raises(ValueError): pf.review(dict(schema=1,mode='repair_transactions',transactions=[dict(entry=265|0x400,coins=200,accept=1)]))


def test_original_c_repair_price_and_mutation(data,tmp_path):
    import ctypes as C
    import subprocess
    from tools.ashfall_devkit.progression_route import repair_transaction
    raw=(pf.GAME/'src/shop/shop/repair.c').read_text()
    price=raw[raw.index('s32 Shop_RepairPrice('):raw.index('/// Runs the repair counter')]
    raw=(pf.GAME/'src/game/game/inventory.c').read_text()
    mutation=raw[raw.index('s32 Inventory_Repair('):raw.index('/// Returns how the action an item performs')]
    pre='''#include <stdint.h>
typedef int32_t s32;
#define INVENTORY_BROKEN 0x400
struct Item { int price; }; static struct Item item;
static struct Item *Item_GetDirectFar(int e){return &item;}
struct Unit { uint16_t inventory[15]; }; static struct Unit unit;
static struct Unit *Unit_Get(int id){return &unit;}
'''
    post='''int quote(int p,int e){item.price=p;return Shop_RepairPrice(e);}
int repair(int e){unit.inventory[0]=e;Inventory_Repair(0,0);return unit.inventory[0];}'''
    src=tmp_path/'repair.c';src.write_text(pre+price+mutation+post)
    so=tmp_path/'repair.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(src),'-o',str(so)],check=True)
    lib=C.CDLL(str(so));lib.quote.argtypes=[C.c_int]*2;lib.quote.restype=C.c_int;lib.repair.argtypes=[C.c_int];lib.repair.restype=C.c_int
    for item in data['items'][1:]:
        for bit in (0,0x400):
            entry=item['id']|bit
            assert repair_transaction(data,entry,999999,True)['cost']==lib.quote(item['price'],entry)
        for bits in (0,0x200,0x400,0x600):
            entry=item['id']|bits
            # Compare the extracted native mutation independent of eligibility.
            assert lib.repair(entry)==entry&~0x400
            model=repair_transaction(data,entry,999999,True)
            if model['outcome']=='repaired': assert model['entry_after']==lib.repair(entry)
    assert lib.repair(0)==0
