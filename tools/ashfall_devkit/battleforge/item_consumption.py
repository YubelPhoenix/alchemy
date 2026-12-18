"""Ordinary consumed battle item: packed inventory and queued-slot mutation.
Only models an item whose use has reached native staging, regardless of hit.
No claim about target eligibility, actor survival, equipment, breakage or RNG.
"""
import hashlib,re
from summon_state import TBS,integer
from djinn_state import top_rows
from status_hit import function
INV=TBS/'src/game/game/inventory.c'
COMPACT=TBS/'src/game/game_internal.h'
STAGING=TBS/'src/battle/battle/staging.c'
TABLE=TBS/'src/game/item_table.c'
ABILITIES=TBS/'src/game/abilities.c'
HEADER=TBS/'include/game/item.h'


def policy():
    sources=(INV,COMPACT,STAGING,TABLE,ABILITIES,HEADER)
    snippets=(function(INV.read_text(),'Inventory_Remove'),
              re.search(r'static inline void Inventory_CompactSlots\(.*?\n\}',COMPACT.read_text(),re.S)[0],
              STAGING.read_text().split('// Spend the item, by its use type.',1)[1].split('} else if (item->useType == ITEM_USE_MAY_BREAK)',1)[0])
    for raw,digest in zip(snippets,PINNED):
        if hashlib.sha256(raw.encode()).hexdigest()!=digest:raise ValueError('native consumed-item policy changed')
    for pattern in (r'INVENTORY_ITEM_ID_MASK = 0x1ff',r'INVENTORY_QUANTITY_MASK = 0xf800',r'INVENTORY_QUANTITY_STEP = 0x800',r'INVENTORY_SLOTS = 15'):
        if not re.search(pattern,HEADER.read_text()):raise ValueError('native inventory layout changed')
    return {str(p.relative_to(TBS)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}

PINNED=('8df364b426cd76cfb7a78910147c1cf38a55d905602766043346136868828bb7', '39af2bf91a1da4c77e47a137f75974a3acdf639a49a402beb9566dd7be349420', '19b5ff6a1471fc39c2a911307fde404298b1439246161642a8fdbfc4da902e28')

def review(c):
    if set(c)!={'schema','mode','unit','slot','inventory','actions'} or c['schema']!=1 or c['mode']!='executed_consumed_item':raise ValueError('explicit executed consumed item required')
    unit=integer(c['unit'],0,7);slot=integer(c['slot'],0,14);bag=c['inventory'];queue=c['actions']
    if not isinstance(bag,list) or len(bag)!=15:raise ValueError('15 native slots required')
    for v in bag:integer(v,0,65535)
    if not isinstance(queue,list) or len(queue)>20:raise ValueError('invalid native queue')
    for row in queue:
        if set(row)!={'unit','kind','parameter','target','range'}:raise ValueError('invalid action record')
        for k in row:integer(row[k],-32768,32767)
    entry=bag[slot];item=entry&0x1ff;rows=top_rows(TABLE)
    if not item or item>=len(rows) or entry&0x600:raise ValueError('not an ordinary unbroken consumable')
    definition=rows[item];m=re.search(r'\.abilityId\s*=\s*(\d+)',definition)
    if '.useType = ITEM_USE_CONSUMED' not in definition or not m:raise ValueError('not a modeled consumed item')
    ability=int(m[1]);arows=top_rows(ABILITIES)
    if 'ABILITY_USABLE_IN_BATTLE' not in arows[ability]:raise ValueError('not a battle item')
    if not any(r['unit']==unit and r['kind']==2 and r['parameter']==slot for r in queue):raise ValueError('missing executed item command')
    sources=policy();after=bag.copy();remaining=[dict(r) for r in queue]
    if entry&0xf800:
        after[slot]-=0x800;result='stack_decrement'
    else:
        after[slot]=0;after=[v for v in after if v];after += [0]*(15-len(after));result='last_removed'
        for row in remaining:
            if row['unit']==unit and row['kind']==2:
                if row['parameter']==slot:row['parameter']=-1
                elif row['parameter']>slot:row['parameter']-=1
    return dict(status='static_pass',scope='executed ordinary consumed item; not eligibility, hit, other use types or target selection',item=item,ability=ability,result=result,inventory_after=after,actions_after=remaining,sources=sources)
