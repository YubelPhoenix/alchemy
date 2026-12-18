import json
from pathlib import Path
import pytest
import progressionforge as pf
import forge_review as fr


@pytest.fixture(scope='module')
def data():
    return pf.load()


def test_actual_inventory(data):
    assert len(data['exp'])==8 and all(len(c)==99 for c in data['exp'].values())
    assert (len(data['items']), len(data['shops']), len(data['djinn'])) == (324, 40, 80)
    # Enemy tables grow through legitimate content additions. Keep the
    # original minimum and compare against Battleforge's live table inventory.
    assert len(data['enemies']) >= 183
    assert len(data['enemies']) == len(pf.bf.load()['enemies'])
    assert [row['row'] for row in data['enemies']] == list(range(len(data['enemies'])))
    assert sum(d['named_id'] for d in data['djinn'])==28
    assert [d['name'] for d in data['djinn'][:7]]==['Mire','Blight','Wither','Shard','Briar','Grave','Barrow']
    assert data['djinn'][41]['name']=='Kiln' and sum(d['name'] is not None for d in data['djinn'])==28
    assert data['shops'][38]['ordinary']==[180,181,187,188,226,227]
    assert data['shops'][39]['ordinary']==[180,181,187,188,226]
    assert data['items'][260]['effects'][0]['amount']==20
    assert {r['symbol'] for r in data['references']} >= {'ITEM_SILT_BOOTS','ITEM_COURIER_BOOTS','ITEM_ASTRAL_CIRCLET','ITEM_KIKUICHIMONJI'}


def test_bad_curve():
    with pytest.raises(ValueError,match='nonmonotone'):
        pf.curves('const u32 gCharacter_LevelExpTable[]={'+','.join(['0','0']*8)+'};',2)


def test_short_curve():
    with pytest.raises(ValueError,match='length'):
        pf.curves('const u32 gCharacter_LevelExpTable[]={0};')


def stock_fixture(values):
    return 'enum { SHOP_STOCK_ITEM_COUNT=24, SHOP_STOCK_ARTIFACT_COUNT=8, SHOP_STOCK_TYPE=32, SHOP_STOCK_COLUMNS=33, SHOP_STOCK_ROWS=1 }; static const s16 sStockTable[SHOP_STOCK_ROWS][SHOP_STOCK_COLUMNS]={{'+','.join(map(str,values))+'}};'


@pytest.mark.parametrize('values,error', [([1,0,2]+[0]*30,'hidden'),([1,1]+[0]*31,'duplicate'),([400]+[0]*32,'integer'),([1]+[0]*31,'columns')])
def test_stock_bad(values,error):
    with pytest.raises(ValueError,match=error): pf.stock(stock_fixture(values),324)


def test_stock_distinguishes_artifacts():
    row=pf.stock(stock_fixture([1]+[0]*23+[2]+[0]*7+[1]),324)[0]
    assert row['ordinary']==[1] and row['artifacts']==[2]


def plan(coins=0,steps=None):
    return dict(name='fixture',coins=coins,party={'Isaac':232463,'Mia':253391},steps=steps if steps is not None else [{'enemy':178,'count':1}])


def test_triple_xp_not_split(data):
    r=pf.budget(data,plan()); assert r['party_xp']=={'Isaac':236663,'Mia':257591} and r['coins']==2250
    assert r['ledger'][0]['levels']=={'Isaac':35,'Mia':35}


def test_level_threshold(data):
    p=plan(); p['party']={'Isaac':262429-4200}
    assert pf.budget(data,p)['ledger'][0]['levels']=={'Isaac':36}


def test_coin_cap(data):
    assert pf.budget(data,plan(999990))['coins']==999999


def test_no_unearned_purchase(data):
    r=pf.budget(data,plan(0,[{'shop':38,'item':181,'quantity':2},{'enemy':178,'count':1}]))
    assert r['problems'] and r['coins']==2250 and r['ledger'][0]['purchased'] is False


def test_funded_purchase(data):
    r=pf.budget(data,plan(0,[{'enemy':178,'count':1},{'shop':38,'item':181,'quantity':2}]))
    assert not r['problems'] and r['coins']==1850


@pytest.mark.parametrize('step,error',[({'enemy':135,'count':1},'override'),({'shop':38,'item':186,'quantity':1},'not ordinary'),({'enemy':True,'count':1},'integer'),({'shop':38,'item':181,'quantity':-1},'integer')])
def test_unmodeled_steps(data,step,error):
    with pytest.raises(ValueError,match=error): pf.budget(data,plan(steps=[step]))


def test_gear_effects_not_collapsed(data):
    r=pf.compare_items(data,'Isaac',260,261)
    assert r['attack_delta']==r['defense_delta']==0 and r['new']['effects']!=r['old']['effects']


@pytest.mark.parametrize('char,old,new,error',[('Ivan',1,2,'cannot equip'),('Isaac',1,260,'not comparable'),('Isaac',180,181,'not comparable')])
def test_gear_invalid(data,char,old,new,error):
    with pytest.raises(ValueError,match=error): pf.compare_items(data,char,old,new)


def test_live_contract():
    r=pf.review({'schema':1,'name':'fixture','budgets':[plan()],'equipment':[]})
    assert r['status']=='static_pass' and r['native_status']=='unverified' and r['balance_acceptance']=='not_evaluated'
    assert all(Path(path).is_file() for path in r['inputs'])
    assert fr.state({'exit_code':0,'report':r},'progression')=='static_pass'


def test_adapter_fails_closed():
    assert fr.state({'exit_code':0,'report':{'status':'static_pass'}},'progression')=='unverified'
    assert fr.state({'exit_code':1,'report':{'status':'failed'}},'progression')=='failed'
