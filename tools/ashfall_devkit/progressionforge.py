#!/usr/bin/env python3
"""Read-only source-backed progression inventory and explicit diagnostic budgets.
Not a campaign route, native reward calculator, or balance acceptance test.
"""
import argparse
from bisect import bisect_right
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent / 'battleforge'))
import battleforge as bf
import reward_math
from tools.qa.combat_data_export import clean, enum_ids

GAME = ROOT / 'games/tbs'
CHARACTERS = ['Isaac','Garet','Ivan','Mia','Felix','Jenna','Sheba','Piers']
ELEMENTS = ['Venus','Mercury','Mars','Jupiter']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(v, lo, hi, label):
    require(type(v) is int and lo <= v <= hi, f'{label}: expected integer {lo}..{hi}, got {v!r}')
    return v


def literal_array(text, symbol):
    match = re.search(r'\b'+symbol+r'\s*(?:\[[^\]]*\])+\s*=\s*\{(.*?)\};', clean(text), re.S)
    require(match is not None, f'missing {symbol}')
    return match[1]


def numbers(text):
    tokens = [x.strip() for x in text.split(',') if x.strip()]
    require(all(re.fullmatch(r'-?(?:0x[0-9a-fA-F]+|[0-9]+)', x) for x in tokens), 'unsupported numeric initializer')
    return [int(x, 0) for x in tokens]


def curves(text, cap=99):
    values = numbers(literal_array(text, 'gCharacter_LevelExpTable'))
    require(len(values) == len(CHARACTERS)*cap, 'experience table length mismatch')
    result = {}
    for i, name in enumerate(CHARACTERS):
        curve = values[i*cap:(i+1)*cap]
        require(curve[0]==0 and all(0 <= v <= 0xffffffff for v in curve) and all(a<b for a,b in zip(curve,curve[1:])), f'{name}: nonmonotone/invalid experience thresholds')
        result[name]=curve
    return result


def item_ids(text):
    return {k:int(v,0) for k,v in re.findall(r'\b(ITEM_\w+)\s*=\s*(0x[0-9a-fA-F]+|\d+)\s*(?=,|\})',clean(text))}


def resolve(value, ids, count, label):
    if isinstance(value,str):
        require(value in ids, f'{label}: unknown ID {value}')
        value=ids[value]
    return integer(value,0,count-1,label)


def stock(text, item_count):
    source=clean(text)
    expected={k:int(v) for k,v in re.findall(r'\b(SHOP_STOCK_\w+)\s*=\s*(\d+)',source)}
    require(all(expected.get(k)==v for k,v in {'SHOP_STOCK_ITEM_COUNT':24,'SHOP_STOCK_ARTIFACT_COUNT':8,'SHOP_STOCK_TYPE':32,'SHOP_STOCK_COLUMNS':33}.items()),'unsupported shop column layout')
    body=literal_array(text,'sStockTable')
    chunks=re.findall(r'\{([^{}]+)\}',body)
    require(not re.sub(r'[\s,]','',re.sub(r'\{[^{}]+\}','',body)), 'unsupported stock initializer')
    require(len(chunks)==expected.get('SHOP_STOCK_ROWS'),'stock row count mismatch')
    result=[]
    for i, chunk in enumerate(chunks):
        values=numbers(chunk)
        require(len(values)==33,f'shop {i}: expected 33 columns')
        row=dict(row=i, type=integer(values[-1],0,2,'shop type'))
        for name,group in [('ordinary',values[:24]),('artifacts',values[24:32])]:
            for v in group: integer(v,0,item_count-1,f'shop {i} item')
            live=[v for v in group if v]
            require(group[:len(live)]==live,f'shop {i}: item hidden after terminator')
            require(len(live)==len(set(live)),f'shop {i}: duplicate {name} item')
            row[name]=live
        result.append(row)
    return result


def load():
    inputs={}
    def read(rel):
        p=GAME/rel; raw=p.read_bytes(); inputs[str(p)]=hashlib.sha256(raw).hexdigest(); return raw.decode()
    cap=re.search(r'^#define UNIT_LEVEL_MAX (\d+)$',read('include/battle/battle_unit.h'),re.M)
    require(cap is not None,'unknown level cap')
    exp=curves(read('src/game/experience_table.c'),int(cap[1]))
    ids=item_ids(read('include/item_ids.h'))
    abilities=enum_ids(read('include/ability_ids.h'))
    ability_count=len(bf.parse_array(GAME/'src/game/abilities.c','gAbilityDefinitions')); read('src/game/abilities.c')
    raw=read('src/game/item_table.c')
    rows=bf.parse_array(GAME/'src/game/item_table.c','gItem_DefinitionTable')
    lines=raw.splitlines()
    effect_rows=[clean('\n'.join(lines[r['line']-1:rows[i+1]['line']-1 if i+1<len(rows) else len(lines)])) for i,r in enumerate(rows)]
    items=[]
    for i,(r,body) in enumerate(zip(rows,effect_rows)):
        f=r['fields']; kind=f.get('type','ITEM_TYPE_NONE')
        require(kind in {'ITEM_TYPE_'+k for k in ('NONE','WEAPON','ARMOR','SHIELD','HELM','BOOTS','PSYNERGY','RING','SHIRT')},f'unknown item type {kind}')
        effects=[dict(kind=k,amount=integer(int(v or 0),-128,127,'effect amount')) for k,v in re.findall(r'\.kind\s*=\s*(EQUIP_EFFECT_\w+)(?:\s*,\s*\.amount\s*=\s*(-?\d+))?',body)]
        require(len(effects)==len(re.findall(r'\.kind\s*=',body)) and len(effects)<=4,f'item {i}: unsupported equipment effect')
        items.append(dict(id=i,name=r['comment'],type=kind,price=integer(f.get('price',0),0,32767,'price'),mask=integer(f.get('equipMask',0),0,65535,'equip mask'),attack=integer(f.get('primaryBonus',0),-32768,32767,'attack'),defense=integer(f.get('secondaryBonus',0),-128,127,'defense'),flags=str(f.get('flags',0)),use_type=str(f.get('useType','ITEM_USE_FREE')),effects=effects,ability=resolve(f.get('abilityId',0),abilities,ability_count,'item ability'),unleash=resolve(f.get('unleashAbility',0),abilities,ability_count,'unleash')))
    for sym,v in ids.items(): integer(v,0,len(items)-1,sym)
    read('include/game/item.h')
    counters=numbers(literal_array(read('src/game/artifact_slots.c'),'gItem_ArtifactSlotTable'))
    require(len(counters)>=len(items) and all(0<=v<=128 for v in counters),'unsupported artifact counters')
    for item,counter in zip(items,counters):item['artifact_counter']=counter
    shops=stock(read('src/shop/shop/artifacts.c'),len(items))
    read('src/shop/shop/run.c'); read('src/shop/shop/buy.c')
    read('src/game/chars.c')
    starts=bf.parse_array(GAME/'src/game/chars.c','gCharacter_DefinitionTable')
    require(len(starts)==8,'character count mismatch')
    starting={name:dict(level=r['fields'].get('startingLevel',0),items=[resolve(v,ids,len(items),'starting item') for v in r['fields'].get('items',[])]) for name,r in zip(CHARACTERS,starts)}
    read('src/game/starting_equipment.c')
    read('src/game/djinn_table.c')
    djinn=bf.parse_array(GAME/'src/game/djinn_table.c','gDjinn_DefinitionTable')
    dheader=read('include/djinn_ids.h')
    stride=re.search(r'^#define DJINN_PER_ELEMENT (\d+)$',dheader,re.M)
    require(stride is not None and len(djinn)==4*int(stride[1]),'Djinn table size mismatch')
    stride=int(stride[1]); d_ids={k:int(v) for k,v in re.findall(r'\b(DJINNI_\w+)\s*=\s*(\d+)',dheader)}
    named=set(d_ids.values()); require(all(0<=i<len(djinn) for i in named),'Djinn ID out of range')
    # Same authoritative English message catalogue as Battleforge; C row comments are legacy labels.
    from summon_state import djinn_names
    read('text/en.po'); names=djinn_names()
    require(len(names)==len(djinn) and {i for i,n in enumerate(names) if n not in ('=','')}==named,'Djinn catalogue/slot identity mismatch')
    drows=[]
    for i,r in enumerate(djinn):
        f=r['fields']; drows.append(dict(id=i,name=names[i] if i in named else None,element=ELEMENTS[i//stride],named_id=i in named,ability=resolve(f.get('abilityId',0),abilities,ability_count,'Djinn ability'),stats={k:integer(f.get(k,0),-128,127,'Djinn stat') for k in ('hp','pp','atk','def','agi','luck')}))
    read('src/game/enemies.c'); read('include/enemy_ids.h'); read('include/heart_campaign.h'); read('include/character.h')
    enemies=[]
    enemy_rows=bf.parse_array(bf.ENEMIES,'gEnemy_Definitions')
    if enemy_rows and enemy_rows[-1]['fields']=={'name':r'\xff'}: enemy_rows.pop()
    for i,r in enumerate(enemy_rows):
        f=r['fields']; enemies.append(dict(row=i,name=r['comment'],level=f.get('level',0),coins=integer(f.get('coins',0),0,65535,'enemy coins'),xp=integer(f.get('experience',0),0,65535,'enemy XP'),drop=resolve(f.get('item',0),ids,len(items),'enemy drop'),chance=f.get('itemChance',0)))
    spoils=clean(read('src/battle/battle/spoils.c'))
    require(re.search(r'spoils->experience\s*\+=\s*enemy->experience\s*\*\s*3\s*;',spoils) and re.search(r'count\s*=\s*BattleUnit_ListLiving\(BATTLE_SIDE_MASK_PARTY,\s*unitIds\)',spoils) and 'ENEMY_ROW_SARAH' in spoils,'unsupported experience reward policy')
    reward_math.pin_rules(spoils)
    sarah_source=read('include/sarah_stage.h')
    sarah=int(re.search(r'^#define ENEMY_ROW_SARAH (\d+)$',sarah_source,re.M)[1])
    stages=reward_math.sarah_stages(clean(sarah_source))
    reward_profiles=reward_math.profiles(enemies,sarah,stages)
    read('src/game/game/levels.c')
    party_source=clean(read('src/game/game/party.c'))
    require(re.search(r'if\s*\(value > 999999\)\s*\{\s*value = 999999;',party_source),'unsupported coin cap')
    # Direct named acquisition references only; no implied execution or route.
    references=[]
    for path in sorted((GAME/'src/scene').iterdir()):
        if path.suffix not in ('.c','.inc') or not path.is_file(): continue
        rel=str(path.relative_to(GAME)); text=read(rel)
        # Preserve line numbers when removing comments.
        source=re.sub(r'/\*.*?\*/|//[^\n]*',lambda m:' ' + '\n'*m[0].count('\n'),text,flags=re.S)
        for pattern,kind,lookup in [(r'\bField_RequestDjinnBattle\s*\([^,;]+,\s*(DJINNI_\w+)\s*\)', 'djinn_battle', d_ids),(r'\bDjinn_JoinParty\s*\([^,;]+,[^,;]+,\s*DJINNI_INDEX\s*\(\s*(DJINNI_\w+)\s*\)\s*\)', 'djinn_join', d_ids),(r'\b(?:PartyInventory_Add|FIND_ITEM)\s*\(\s*(ITEM_\w+)\s*\)', 'item_grant_reference', ids)]:
            for m in re.finditer(pattern,source):
                require(m[1] in lookup, f'unknown acquisition symbol {m[1]}')
                references.append(dict(kind=kind,symbol=m[1],id=lookup[m[1]],source=rel,line=source.count('\n',0,m.start())+1))
    return dict(references=references,exp=exp,items=items,shops=shops,starting=starting,djinn=drows,enemies=enemies,sarah=sarah,sarah_stages=stages,reward_profiles=reward_profiles,inputs=inputs)


def compare_items(data, char, old, new):
    require(char in CHARACTERS,'unknown character')
    a,b=[data['items'][integer(x,1,len(data['items'])-1,'item')] for x in (old,new)]
    require(a['type']==b['type'] and a['type'] not in ('ITEM_TYPE_NONE','ITEM_TYPE_PSYNERGY'),'not comparable equipment slots')
    mask=1<<CHARACTERS.index(char)
    require(a['mask']&mask and b['mask']&mask,'character cannot equip both items')
    return dict(character=char,old=a,new=b,attack_delta=b['attack']-a['attack'],defense_delta=b['defense']-a['defense'],price_delta=b['price']-a['price'],note='raw item deltas; effects, curse, unleash and class multipliers not reduced to a score')


def budget(data, plan):
    require(set(plan)=={'name','party','coins','steps'},'invalid budget fields')
    require(isinstance(plan['name'],str) and plan['name'],'budget name required')
    require(isinstance(plan['party'],dict) and 1<=len(plan['party'])<=4,'explicit living party XP required')
    party={c:integer(v,0,0xffffffff,'initial XP') for c,v in plan['party'].items() if c in CHARACTERS}
    require(len(party)==len(plan['party']),'unknown party member')
    coins=integer(plan['coins'],0,999999,'initial coins'); ledger=[]; problems=[]
    require(isinstance(plan['steps'],list) and 0<len(plan['steps'])<=200,'bounded steps required')
    for i,s in enumerate(plan['steps']):
        require(isinstance(s,dict),'invalid step')
        before=coins
        if set(s) in ({'enemy','count'},{'enemy','count','sarah_stage'}):
            row=integer(s['enemy'],0,len(data['enemies'])-1,'enemy row'); n=integer(s['count'],1,1000,'defeats')
            base,xp,level=reward_math.ordinary_reward(data,row,s); gain=xp*n; coins=min(999999,coins+base*n)
            party={c:integer(v+gain,0,0xffffffff,'XP total') for c,v in party.items()}
            detail=dict(enemy=row,defeats=n,xp_each=gain,nominal_coin_gain=base*n,coin_gain=coins-before,**({'sarah_stage':s['sarah_stage']} if 'sarah_stage' in s else {}))
        elif set(s)=={'shop','item','quantity'}:
            shop=data['shops'][integer(s['shop'],0,len(data['shops'])-1,'shop row')]; item=integer(s['item'],1,len(data['items'])-1,'item'); qty=integer(s['quantity'],1,1000,'quantity')
            require(item in shop['ordinary'],'not ordinary stock; artifact availability needs separate model')
            cost=data['items'][item]['price']*qty
            detail=dict(shop=shop['row'],item=item,quantity=qty,cost=cost)
            if coins<cost:
                problems.append(f'step {i}: purchase costs {cost}, only {coins} coins available'); detail['purchased']=False
            else:
                coins-=cost; detail['purchased']=True
        else: raise ValueError('unsupported budget step')
        ledger.append(dict(step=i,coins_before=before,coins_after=coins,levels={c:bisect_right(data['exp'][c],v) for c,v in party.items()},**detail))
    return dict(name=plan['name'],ledger=ledger,coins=coins,party_xp=party,problems=problems)


def review(plan):
    if isinstance(plan,dict) and plan.get('mode')=='difficulty_feedback':
        require(set(plan)=={'schema','mode','contract'} and plan['schema']==1,'explicit difficulty comparison required')
        import difficulty_feedback
        return difficulty_feedback.review(plan['contract'])
    if isinstance(plan,dict) and plan.get('mode')=='battle_reward_feedback':
        require(set(plan)=={'schema','mode','contract'} and plan['schema']==1,'explicit battle outcome required')
        import reward_feedback
        return reward_feedback.review(plan['contract'])
    if isinstance(plan,dict) and plan.get('mode')=='repair_transactions':
        require(set(plan)=={'schema','mode','transactions'} and plan['schema']==1 and isinstance(plan['transactions'],list) and 1<=len(plan['transactions'])<=64,'explicit bounded repair transaction contract required')
        from tools.ashfall_devkit.progression_route import repair_transaction, pin_inventory_rules, pin_repair_rules
        d=load();pin_inventory_rules(GAME,d['inputs']);pin_repair_rules(GAME,d['inputs']);transactions=[]
        for q in plan['transactions']:
            require(isinstance(q,dict) and set(q)=={'entry','coins','accept'},'invalid repair transaction')
            transactions.append(repair_transaction(d,**q))
        return dict(status='static_pass',native_status='unverified',balance_acceptance='not_evaluated',transactions=transactions,inputs=d['inputs'])
    if isinstance(plan,dict) and plan.get('mode')=='sale_transactions':
        require(set(plan)=={'schema','mode','transactions'} and plan['schema']==1 and isinstance(plan['transactions'],list) and 1<=len(plan['transactions'])<=64,'explicit bounded sale transaction contract required')
        from tools.ashfall_devkit.progression_route import sale_transaction, pin_inventory_rules
        d=load();pin_inventory_rules(GAME,d['inputs']);transactions=[]
        for q in plan['transactions']:
            require(isinstance(q,dict) and set(q)=={'entry','quantity','coins','stock_before','accept'},'invalid sale transaction')
            transactions.append(sale_transaction(d,**q))
        return dict(status='static_pass',native_status='unverified',balance_acceptance='not_evaluated',transactions=transactions,inputs=d['inputs'])
    if isinstance(plan,dict) and plan.get('mode')=='sale_quotes':
        require(set(plan)=={'schema','mode','quotes'} and plan['schema']==1 and isinstance(plan['quotes'],list) and 1<=len(plan['quotes'])<=1024,'explicit bounded sale quote contract required')
        from tools.ashfall_devkit.progression_route import sale_quote, pin_inventory_rules
        d=load();pin_inventory_rules(GAME,d['inputs']); quotes=[]
        for q in plan['quotes']:
            require(isinstance(q,dict) and set(q)=={'entry','quantity'},'invalid sale quote')
            quotes.append(sale_quote(d,q['entry'],q['quantity']))
        return dict(status='static_pass',native_status='unverified',balance_acceptance='not_evaluated',quotes=quotes,inputs=d['inputs'])
    require(isinstance(plan,dict) and type(plan.get('schema')) is int and plan['schema'] in (1,2),'expected progression schema 1 or 2')
    advanced=plan['schema']==2
    require(set(plan)==({'schema','name','budgets','equipment','routes'} if advanced else {'schema','name','budgets','equipment'}) and isinstance(plan['name'],str),'invalid progression fields')
    require(isinstance(plan['budgets'],list) and isinstance(plan['equipment'],list) and (plan['budgets'] or plan['equipment'] or (advanced and plan['routes'])),'nonempty contracts required')
    d=load(); budgets=[budget(d,p) for p in plan['budgets']]; equipment=[]
    for p in plan['equipment']:
        require(set(p)=={'character','old','new'},'invalid equipment comparison')
        equipment.append(compare_items(d,p['character'],p['old'],p['new']))
    errors=[e for b in budgets for e in b['problems']]
    routes=[]
    if advanced:
        from tools.ashfall_devkit.progression_route import route, pin_inventory_rules
        require(isinstance(plan['routes'],list) and 1<=len(plan['routes'])<=16,'bounded routes required')
        pin_inventory_rules(GAME,d['inputs'])
        routes=[route(d,p) for p in plan['routes']]
        errors.extend(e for r in routes for e in r['problems'])
    return dict(status='failed' if errors else 'static_pass',native_status='unverified',balance_acceptance='not_evaluated',inputs=d['inputs'],inventory={k:d[k] for k in ('exp','items','shops','starting','djinn','enemies','references','reward_profiles')},budgets=budgets,equipment=equipment,**({'routes':routes} if advanced else {}),errors=errors,limitations=('Schema 2 routes model declared stage order, ordinary purchases and unbroken non-artifact resale, explicit survivors, inventory, equipment and source-indexed reward attempts only; Reward inventory exposes single-enemy Djinn bonus bounds and raw drop-roll chances; budgets count only explicit ordinary rewards or declared Sarah stages. No actual route, realized bonus/drop, artifact, transfer, class or native balance proof.' if advanced else 'Explicit defeated enemies, surviving party and ordinary purchases only. Named scene references are not acquisition proof. Reward inventory includes bounded Djinn bonus and single-roll drop probability; budgets count only explicit ordinary rewards or declared Sarah stages. No encounter reachability, actual drops, Djinn acquisition, artifacts, discounts, inventory capacity, or natural-route claims.'))


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('plan',type=Path); p.add_argument('--out',type=Path,required=True); a=p.parse_args()
    try:
        r=review(json.loads(a.plan.read_text())); a.out.write_text(json.dumps(r,indent=2)+'\n')
    except (ValueError,OSError,KeyError,TypeError) as e: p.error(str(e))
    return 1 if r['status']=='failed' else 0


if __name__=='__main__': sys.exit(main())
