"""Explicit, bounded resource itinerary; not a natural route or combat simulation.
A grant is an authored diagnostic attempt at an indexed source reference, not
proof that the trigger is reachable or its actual one-shot flag is correct.
"""
from bisect import bisect_right
from copy import deepcopy
import hashlib
import re

from tools.ashfall_devkit.progressionforge import CHARACTERS, integer, require, reward_math

SLOTS = 15
STACK = 30
FLAGS = {'ITEM_CURSED','ITEM_CANNOT_UNEQUIP','ITEM_RARE','ITEM_INDISPENSABLE','ITEM_STACKABLE'}


def pin_inventory_rules(game, inputs):
    rules = {
        'include/game/item.h': [r'INVENTORY_SLOTS\s*=\s*15\b', r'ITEM_STACKABLE\s*=\s*0x10\b', r'INVENTORY_ITEM_ID_MASK\s*=\s*0x1ff\b', r'INVENTORY_EQUIPPED\s*=\s*0x200\b', r'INVENTORY_BROKEN\s*=\s*0x400\b', r'INVENTORY_QUANTITY_SHIFT\s*=\s*11\b'],
        'src/game/game/inventory.c': [r'if \(count > 29\)\s*return -1;', r'if \(Inventory_AddItem\(unitId, itemId\) >= 0\)', r'if \(item->flags & ITEM_CANNOT_UNEQUIP\)', r'if \(type != ITEM_TYPE_PSYNERGY\)'],
        'src/shop/shop/buy.c': [r'#define SHOP_STACK_LIMIT 30\b', r'salePrice = salePrice \* 3 / 4;', r'salePrice = 0;', r'salePrice = salePrice / 2;'],
        'src/shop/shop/sell.c': [r'if \(total == 0\)',r'item->flags & ITEM_CANNOT_UNEQUIP',r'Inventory_DiscardFar\(unitId, slot\);',r'Party_AdjustCoinsFar\(total\);'],
        'src/game/game/party.c': [r'\*unitIds\+\+ = gSaveBlock.party\[index\];'],
        'src/menu/menu/use.c': [r'item->useType == ITEM_USE_CONSUMED'],
    }
    for rel, patterns in rules.items():
        p=game/rel; raw=p.read_bytes(); text=raw.decode()
        require(all(re.search(pat,text) for pat in patterns),f'unsupported inventory policy: {rel}')
        inputs[str(p)]=hashlib.sha256(raw).hexdigest()


def flags(item):
    tokens=set(item['flags'].split(' | '))
    require(tokens=={'0'} or tokens<=FLAGS,'unsupported item flags')
    return tokens


def item_at(data, value):
    return data['items'][integer(value,1,len(data['items'])-1,'item')]


def compatible(char, item):
    return item['type']!='ITEM_TYPE_NONE' and bool(item['mask'] & (1<<CHARACTERS.index(char)))


def add_one(bag, item):
    if 'ITEM_STACKABLE' in flags(item):
        for entry in bag:
            if entry['item']==item['id']:
                if entry['quantity']==STACK: return False
                entry['quantity']+=1
                return True
    if len(bag)==SLOTS: return False
    bag.append(dict(item=item['id'],quantity=1,equipped=False))
    return True


def initial_bag(data, char, entries):
    require(isinstance(entries,list) and len(entries)<=SLOTS,'invalid initial bag')
    bag=[]; stacks=set(); types=set()
    for entry in entries:
        require(isinstance(entry,dict) and set(entry)=={'item','quantity','equipped'} and type(entry['equipped']) is bool,'invalid inventory entry')
        item=item_at(data,entry['item']); stackable='ITEM_STACKABLE' in flags(item)
        integer(entry['quantity'],1,STACK if stackable else 1,'initial quantity')
        if stackable:
            require(item['id'] not in stacks,'duplicate initial stack'); stacks.add(item['id'])
        if entry['equipped']:
            require(compatible(char,item),'ineligible initial equipment')
            if item['type']!='ITEM_TYPE_PSYNERGY':
                require(item['type'] not in types,'duplicate equipped slot'); types.add(item['type'])
        bag.append(dict(entry))
    return bag


def native_inventory_checkpoint(data, expected, character, coins, slots):
    """Strict ordinary, unbroken native inventory/coin readback against a route snapshot.

    This is comparison only: never write a save, assume access, or certify broken/artifact state.
    Raw slot order, equipped bit, stack size and all empty tail entries must match.
    """
    from tools.ashfall_devkit.progressionforge import GAME
    pin_inventory_rules(GAME,{})
    require(character in expected['bags'], 'unknown checkpoint recipient')
    integer(coins,0,999999,'native coins')
    require(isinstance(slots,(tuple,list)) and len(slots)==SLOTS,'native bag must contain 15 slots')
    for slot in slots: integer(slot,0,65535,'native slot')
    bag=initial_bag(data,character,expected['bags'][character])
    encoded=[entry['item'] | (0x200 if entry['equipped'] else 0) | ((entry['quantity']-1)<<11) for entry in bag]
    encoded += [0]*(SLOTS-len(encoded))
    mismatches=[i for i,(a,b) in enumerate(zip(encoded,slots)) if a!=b]
    return dict(ok=coins==expected['coins'] and not mismatches,character=character,expected_coins=expected['coins'],native_coins=coins,expected_slots=encoded,native_slots=list(slots),mismatched_slots=mismatches,scope='ordinary unbroken inventory and coins only')


def sale_price(item):
    """Ordinary, unbroken entry only; route inventory has no broken bit."""
    return 0 if 'ITEM_INDISPENSABLE' in flags(item) else item['price']*3//4


def sale_quote(data, entry, quantity):
    """Quote selected raw inventory entry using actual Shop_SalePrice/SellItem.
    No inventory mutation, artifact stock accounting, or shop reachability.
    """
    from tools.ashfall_devkit.progressionforge import GAME
    pin_inventory_rules(GAME,{})
    entry=integer(entry,0,65535,'raw inventory entry')
    item=item_at(data,entry&0x1ff); f=flags(item)
    stored=(entry>>11)+1; stackable='ITEM_STACKABLE' in f
    require(stored<=STACK and (stackable or stored==1),'invalid stored quantity')
    qty=integer(quantity,1,stored,'selected quantity')
    broken=bool(entry&0x400); equipped=bool(entry&0x200)
    price=0 if 'ITEM_INDISPENSABLE' in f else item['price']//2 if broken else item['price']*3//4
    refusal='zero offer' if not price else 'equipped item cannot be removed' if equipped and 'ITEM_CANNOT_UNEQUIP' in f else None
    return dict(item=item['id'],raw_entry=entry,broken=broken,equipped=equipped,stored_quantity=stored,quantity=qty,unit_price=price,offer=price*qty,refusal=refusal,artifact_counter=item['artifact_counter'],scope='quote only; no sale execution or artifact counter mutation')


def sale_transaction(data, entry, quantity, coins, stock_before, accept):
    """One selected raw-entry sale, including bounded rare counter return.
    Caller supplies pre-transaction stock; no shop access/purchase simulation.
    """
    from tools.ashfall_devkit.progressionforge import GAME
    raw=(GAME/'src/game/game/inventory.c').read_text()
    require(all(x in raw for x in ('Item_AdjustCounter(item, 1);','counter = gItem_ArtifactSlotTable[itemId & itemIdMask];','RareItemStock_Adjust(counter - 1, delta)','else if (value > 99)','data[counter_slot] = value;')),'native artifact return policy changed')
    party=(GAME/'src/game/game/party.c').read_text()
    require('999999' in party and 'Party_AdjustCoins(' in party,'native coin policy changed')
    q=sale_quote(data,entry,quantity); coins=integer(coins,0,999999,'coins');require(type(accept) is bool,'explicit accept decision required')
    if q['artifact_counter']:stock_before=integer(stock_before,0,99,'artifact stock')
    else:require(stock_before is None,'ordinary item has no artifact counter')
    sold=accept and q['refusal'] is None
    remaining=q['stored_quantity']-(quantity if sold else 0)
    after_entry=(entry&0x7ff)|((remaining-1)<<11) if remaining else 0
    after_stock=min(99,stock_before+quantity) if sold and stock_before is not None else stock_before
    return dict(quote=q,sold=sold,coins_before=coins,coins_after=min(999999,coins+q['offer']) if sold else coins,entry_after=after_entry,artifact_stock_before=stock_before,artifact_stock_after=after_stock,scope='selected entry and selected artifact counter only; no full bag or artifact purchase/access')


def pin_repair_rules(game, inputs):
    rules = {
        'include/game/item.h': ['#define ITEM_USE_MAY_BREAK 2', 'ITEM_CANNOT_UNEQUIP = 2'],
        'src/shop/shop/repair.c': ['Item_GetDirectFar(inventoryEntry)->price / 4', 'if ((inventoryEntry & INVENTORY_BROKEN) == 0)', 'if (useType != ITEM_USE_MAY_BREAK)', 'if (!(unit->inventory[slot] & INVENTORY_BROKEN))', 'if ((unit->inventory[slot] & INVENTORY_EQUIPPED) && (useType & item->flags))', 'if (repairCost > gSaveBlock.coins)', 'if (Shop_AskYesNo(0) != 0)', 'unit->inventory[slot] = savedEntry;', 'Inventory_RepairFar(unitId, slot);', 'Party_AdjustCoinsFar(-repairCost);'],
        'src/game/game/inventory.c': ['inv->inventory[slot] &= ~INVENTORY_BROKEN;'],
        'src/shop/shop/buy.c': ['if (Shop_AskYesNo(0) != 0)', 'Inventory_EquipFar(unitId, slot);'],
    }
    for rel, patterns in rules.items():
        raw=(game/rel).read_bytes()
        require(all(p in raw.decode() for p in patterns), f'unsupported repair policy: {rel}')
        inputs[str(game/rel)]=hashlib.sha256(raw).hexdigest()


def repair_transaction(data, entry, coins, accept):
    """Selected entry repair, declining any subsequent equip offer.
    No acquisition, shop reachability, or automatic equip/resale simulation.
    """
    from tools.ashfall_devkit.progressionforge import GAME
    pin_inventory_rules(GAME,{})
    pin_repair_rules(GAME,{})
    entry=integer(entry,1,65535,'raw entry')
    item=item_at(data,entry&0x1ff); f=flags(item)
    require((entry>>11)+1 <= (STACK if 'ITEM_STACKABLE' in f else 1),'invalid stored quantity')
    coins=integer(coins,0,999999,'coins'); require(type(accept) is bool,'explicit repair decision required')
    cost=item['price']//4 if entry&0x400 else 0
    refusal=('cannot break' if item['use_type']!='ITEM_USE_MAY_BREAK' else
             'not damaged' if not entry&0x400 else
             'equipped item cannot be removed' if entry&0x200 and 'ITEM_CANNOT_UNEQUIP' in f else
             'insufficient coins' if cost>coins else None)
    applied=accept and refusal is None
    return dict(item=item['id'],entry_before=entry,entry_after=entry&~0x400 if applied else entry,
                coins_before=coins,coins_after=coins-cost if applied else coins,cost=cost,
                refusal=refusal,outcome='repaired' if applied else 'refused' if refusal else 'cancelled',
                artifact_stock_changed=False,scope='selected repair; any subsequent equip offer declined')


def snapshot(data, roster, xp, coins, bags, claimed):
    return dict(coins=coins,levels={c:bisect_right(data['exp'][c],xp[c]) for c in roster},xp=dict(xp),
                bags=deepcopy(bags),free_slots={c:SLOTS-len(bags[c]) for c in roster},
                raw_equipment={c:dict(attack=sum(data['items'][e['item']]['attack'] for e in bags[c] if e['equipped']),
                    defense=sum(data['items'][e['item']]['defense'] for e in bags[c] if e['equipped']),
                    effects=[dict(item=e['item'],**effect) for e in bags[c] if e['equipped'] for effect in data['items'][e['item']]['effects']]) for c in roster},
                claimed_references=len(claimed))


def route(data, plan):
    require(isinstance(plan,dict) and set(plan)=={'name','roster','coins','initial','stages'},'invalid route fields')
    require(isinstance(plan['name'],str) and plan['name'],'route name required')
    roster=plan['roster']; require(isinstance(roster,list) and 1<=len(roster)<=4 and all(c in CHARACTERS for c in roster) and len(set(roster))==len(roster),'invalid ordered party roster')
    require(isinstance(plan['initial'],dict) and set(plan['initial'])==set(roster),'initial roster mismatch')
    xp={}; bags={}
    for c in roster:
        init=plan['initial'][c]; require(set(init)=={'xp','bag'},'invalid initial character')
        xp[c]=integer(init['xp'],0,0xffffffff,'initial XP'); bags[c]=initial_bag(data,c,init['bag'])
    coins=integer(plan['coins'],0,999999,'initial coins'); claimed=set(); completed=set(); seen=set(); ledger=[]; problems=[]
    refs={(r['source'],r['line'],r['id']) for r in data['references'] if r['kind']=='item_grant_reference'}
    initial=snapshot(data,roster,xp,coins,bags,claimed)
    stages=plan['stages']; require(isinstance(stages,list) and 1<=len(stages)<=40,'bounded stages required')
    for stage in stages:
        require(isinstance(stage,dict) and set(stage)=={'id','requires','steps','checkpoints'},'invalid stage fields')
        sid=stage['id']; require(isinstance(sid,str) and sid and sid not in seen,'duplicate or invalid stage'); seen.add(sid)
        deps=stage['requires']; require(isinstance(deps,list) and all(isinstance(d,str) for d in deps) and len(set(deps))==len(deps) and set(deps)<=seen-{sid},'stage prerequisite not earlier in declared order')
        require(isinstance(stage['steps'],list) and 1<=len(stage['steps'])<=200 and isinstance(stage['checkpoints'],list) and len(stage['checkpoints'])<=100,'bounded steps/checkpoints required')
        before=snapshot(data,roster,xp,coins,bags,claimed); events=[]; errors=[]
        if not set(deps)<=completed:
            errors.append('stage blocked by failed prerequisite')
        else:
            for i,step in enumerate(stage['steps']):
                require(isinstance(step,dict),'invalid step'); keys=set(step); err=None; detail={}
                if keys in ({'enemy','count','survivors'},{'enemy','count','survivors','sarah_stage'}):
                    row=integer(step['enemy'],0,len(data['enemies'])-1,'enemy row'); n=integer(step['count'],1,1000,'defeats'); sv=step['survivors']
                    require(isinstance(sv,list) and sv and all(c in roster for c in sv) and len(set(sv))==len(sv),'invalid survivors')
                    base,award,level=reward_math.ordinary_reward(data,row,step); gain=award*n
                    levels_before={c:bisect_right(data['exp'][c],xp[c]) for c in roster}
                    for c in sv: xp[c]=integer(xp[c]+gain,0,0xffffffff,'XP total')
                    old=coins; coins=min(999999,coins+base*n); detail=dict(xp_each=gain,coin_gain=coins-old,enemy_table_level=level,party_levels_before=levels_before,party_minus_enemy_level={c:v-level for c,v in levels_before.items()},**({'sarah_stage':step['sarah_stage']} if 'sarah_stage' in step else {}))
                elif keys=={'shop','item','quantity','recipient'}:
                    c=step['recipient']; require(c in roster,'unknown recipient'); item=item_at(data,step['item']); qty=integer(step['quantity'],1,STACK,'purchase quantity')
                    shop=data['shops'][integer(step['shop'],0,len(data['shops'])-1,'shop row')]; require(item['id'] in shop['ordinary'],'not ordinary stock')
                    require(qty==1 or 'ITEM_STACKABLE' in flags(item),'nonstackable purchase must be one item')
                    cost=item['price']*qty; trial=deepcopy(bags[c]); detail=dict(cost=cost)
                    if coins<cost: err='insufficient coins'
                    elif not all(add_one(trial,item) for _ in range(qty)): err='recipient inventory full or stack limit reached'
                    else: bags[c]=trial; coins-=cost
                elif keys=={'sell','slot','quantity'}:
                    c=step['sell']; require(c in roster,'unknown seller')
                    slot=integer(step['slot'],0,SLOTS-1,'sale slot'); qty=integer(step['quantity'],1,STACK,'sale quantity')
                    if slot>=len(bags[c]): err='sale slot empty'
                    else:
                        entry=bags[c][slot];item=item_at(data,entry['item']);price=sale_price(item)
                        detail=dict(item=item['id'],unit_price=price,requested_quantity=qty)
                        if qty>entry['quantity']:err='sale quantity exceeds selected stack'
                        elif not price:err='shop will not buy item'
                        elif entry['equipped'] and 'ITEM_CANNOT_UNEQUIP' in flags(item):err='equipped item cannot be removed'
                        elif item['artifact_counter'] or 'ITEM_RARE' in flags(item):err='artifact resale stock not modeled'
                        else:
                            old=coins;coins=min(999999,coins+price*qty);entry['quantity']-=qty
                            if entry['quantity']==0:bags[c].pop(slot)
                            detail.update(nominal_proceeds=price*qty,coin_gain=coins-old)
                elif keys=={'grant','expect'}:
                    g=step['grant']; require(isinstance(g,dict) and set(g)=={'source','line','item'},'invalid grant reference')
                    item=item_at(data,g['item']); key=(g['source'],integer(g['line'],1,1000000,'source line'),item['id']); require(key in refs,'unknown source grant reference')
                    require(step['expect'] in ('received','full'),'invalid grant expectation')
                    if key in claimed: err='duplicate declared one-time grant'
                    else:
                        # Commit only the actual modeled receipt; a full bag does not consume the reference.
                        recipient=next((c for c in roster if add_one(bags[c],item)),None)
                        actual='received' if recipient is not None else 'full'; detail=dict(outcome=actual,recipient=recipient)
                        if recipient is not None: claimed.add(key)
                        if actual!=step['expect']: err=f'grant expected {step["expect"]}, got {actual}'
                elif keys=={'consume','item','quantity'}:
                    c=step['consume']; require(c in roster,'unknown recipient'); item=item_at(data,step['item']); qty=integer(step['quantity'],1,STACK,'consume quantity')
                    require(item.get('use_type')=='ITEM_USE_CONSUMED','not a consumed item')
                    trial=deepcopy(bags[c]); remaining=qty
                    for entry in trial[:]:
                        if entry['item']==item['id'] and not entry['equipped']:
                            n=min(remaining,entry['quantity']); entry['quantity']-=n; remaining-=n
                            if not entry['quantity']: trial.remove(entry)
                    if remaining: err='insufficient consumable inventory'
                    else: bags[c]=trial
                elif keys=={'equip','item'}:
                    c=step['equip']; require(c in roster,'unknown recipient'); item=item_at(data,step['item'])
                    entry=next((e for e in bags[c] if e['item']==item['id'] and e['equipped']),None) or next((e for e in bags[c] if e['item']==item['id']),None)
                    if entry is None: err='equipment not owned by recipient'
                    elif not compatible(c,item): err='ineligible equipment'
                    elif not entry['equipped']:
                        prior=next((e for e in bags[c] if e['equipped'] and data['items'][e['item']]['type']==item['type']),None) if item['type']!='ITEM_TYPE_PSYNERGY' else None
                        if prior and 'ITEM_CANNOT_UNEQUIP' in flags(data['items'][prior['item']]): err='equipped item cannot be removed'
                        else:
                            if prior: prior['equipped']=False
                            entry['equipped']=True
                else: raise ValueError('unsupported route step')
                events.append(dict(step=i,action=step,ok=err is None,error=err,**detail))
                if err: errors.append(f'step {i}: {err}')
            for check in stage['checkpoints']:
                require(isinstance(check,dict),'invalid checkpoint'); keys=set(check)
                if keys=={'min_coins'}:
                    ok=coins>=integer(check['min_coins'],0,999999,'coin reserve')
                elif keys in ({'character','min_level'},{'character','min_level','max_level'}):
                    c=check['character']; require(c in roster,'unknown checkpoint character'); floor=integer(check['min_level'],1,len(data['exp'][c]),'level floor')
                    ceiling=integer(check.get('max_level',len(data['exp'][c])),floor,len(data['exp'][c]),'level ceiling')
                    ok=floor<=bisect_right(data['exp'][c],xp[c])<=ceiling
                elif keys=={'character','item','min_quantity'}:
                    c=check['character']; require(c in roster,'unknown checkpoint character'); item=item_at(data,check['item']); ok=sum(e['quantity'] for e in bags[c] if e['item']==item['id'])>=integer(check['min_quantity'],1,SLOTS*STACK,'item reserve')
                elif keys=={'character','equipped'}:
                    c=check['character']; require(c in roster,'unknown checkpoint character'); item=item_at(data,check['equipped']); ok=any(e['item']==item['id'] and e['equipped'] for e in bags[c])
                else: raise ValueError('unsupported checkpoint')
                if not ok: errors.append(f'checkpoint not met: {check}')
        if not errors: completed.add(sid)
        problems.extend(f'{sid}: {e}' for e in errors)
        ledger.append(dict(id=sid,before=before,after=snapshot(data,roster,xp,coins,bags,claimed),events=events,errors=errors))
    return dict(name=plan['name'],initial=initial,stages=ledger,problems=problems,final=snapshot(data,roster,xp,coins,bags,claimed),native_status='unverified')
