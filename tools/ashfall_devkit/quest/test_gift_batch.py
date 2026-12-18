"""Compile generated batch code against verbatim native inventory primitives.
Host harness only: actual engine Add/HasSpace functions, stubbed party access/UI.
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import quest_gen as q


def native_fn(source, name):
    start = source.index('s32 '+name+'(')
    opening = source.index('{', start)
    depth = 1
    end = opening+1
    while depth:
        depth += (source[end] == '{') - (source[end] == '}')
        end += 1
    return source[start:end]


def test_exact_native_primitives_rollback(tmp_path):
    source = (ROOT/'games/tbs/src/game/game/inventory.c').read_text()
    native = '\n'.join(native_fn(source, n) for n in ('Inventory_Count','PartyInventory_HasSpace','Inventory_AddItem','PartyInventory_Add'))
    harness = r'''
#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef int32_t s32; typedef uint32_t u32; typedef int16_t s16; typedef uint16_t u16;
enum { INVENTORY_SLOTS=15, INVENTORY_ITEM_ID_MASK=0x1ff, INVENTORY_ENTRY_MASK=0x7ff,
 INVENTORY_QUANTITY_SHIFT=11, ITEM_STACKABLE=0x10, MUS_TREASURE_FOUND=1,
 MESSAGE_ARGUMENT_ITEM=1, MsgColossoIsaacGotItem=1 };
struct Unit { u16 inventory[15]; } units[8];
struct ItemDefinition { int flags; } definition;
struct { int leaderActorId; } gSaveBlock;
static int members, receipts;
static struct Unit *Unit_Get(int id) { return &units[id]; }
static struct ItemDefinition *Item_GetDirect(int item) { (void)item; return &definition; }
static int Party_ListMembers(s16 *out) { int i; for(i=0;i<members;i++) out[i]=i; return members; }
static void Sound_PlaySong(int n) { (void)n; }
static void MessageArgument_Push(int n,int m) { (void)n;(void)m; }
static void FieldMessage_Show(int n,int m) { (void)n;(void)m; receipts++; }
'''
    cases = r'''
int main(void) {
 struct Unit before[8]; int i;
 members=1; definition.flags=ITEM_STACKABLE;
 /* 29 bombs, free slots: one add succeeds, second must fail. */
 units[0].inventory[0]=226|(28<<11); units[0].inventory[1]=0x210;
 memcpy(before,units,sizeof units);
 assert(!Q_GiveBatch(226,3)); assert(!memcmp(before,units,sizeof units)); assert(receipts==0);
 /* Enough space in an existing stack. */
 units[0].inventory[0]=226|(26<<11);
 assert(Q_GiveBatch(226,3)); assert(units[0].inventory[0]==(226|(29<<11))); Q_BatchReceipt(226); assert(receipts==1);
 /* Fresh new stack. */
 memset(units,0,sizeof units); assert(Q_GiveBatch(226,3)); assert(units[0].inventory[0]==(226|(2<<11)));
 /* All bags full: no forced discard, even if an old stack could grow. */
 for(i=1;i<15;i++) units[0].inventory[i]=16;
 memcpy(before,units,sizeof units); assert(!Q_GiveBatch(226,3)); assert(!memcmp(before,units,sizeof units));
 /* Two members: native party order allows overflow to second member. */
 memset(units,0,sizeof units); members=2; units[0].inventory[0]=226|(28<<11);
 assert(Q_GiveBatch(226,3)); assert(units[0].inventory[0]==(226|(29<<11))); assert(units[1].inventory[0]==(226|(1<<11)));
 /* Partial writes to two members must both roll back. */
 units[0].inventory[0]=226|(28<<11); units[1].inventory[0]=226|(28<<11);
 memcpy(before,units,sizeof units); assert(!Q_GiveBatch(226,3)); assert(!memcmp(before,units,sizeof units));
 /* A config's stackable assertion cannot override the actual item table. */
 definition.flags=0; assert(!Q_GiveBatch(226,3)); assert(!memcmp(before,units,sizeof units));
 return 0;
}
'''
    p=tmp_path/'batch.c'; p.write_text(harness+native+'\n'+q.gift_batch_source('Q')+'\n'+cases)
    exe=tmp_path/'batch'
    subprocess.run(['cc','-std=c99','-Wall','-Wextra','-Werror',str(p),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)


def test_multi_flags_follow_transaction():
    g=q.Gen({'id':'x','messages':{}},ROOT,'gpt'); g.fn='Q'; g.flags={'f':('FLAG_X_F',0xaaa)}; g.msgname={}
    code='\n'.join(g.code([{'give_item':'ITEM_SMOKE_BOMB','count':3,'stackable':True,'once_flag':'f'}],'actor',1))
    assert 'PartyInventory_GiveItem' not in code and 'GiveMore' not in code
    assert code.index('if (!Q_GiveBatch(ITEM_SMOKE_BOMB, 3))') < code.index('} else {') < code.index('GameFlag_Set') < code.index('Q_BatchReceipt')


def test_impossible_batch_rejected():
    cfg=json.loads((HERE/'examples/demo_watch_patrol.json').read_text())
    cfg['npcs'][0]['when'][1]['script'][1]['count']=241
    with pytest.raises(SystemExit,match='eight native stacks'): q.validate(cfg)
