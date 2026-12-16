#!/usr/bin/env python3
"""Vault field preparation changes the specific enemy's inventory, not shared tables."""
import re
import unittest
from pathlib import Path
from test_pass295_continuity import section, run_c
ROOT = Path(__file__).resolve().parents[2]

class VaultPreparation(unittest.TestCase):
    def test_supply_choice(self):
        src = section('log_rooms_a.c', 'static void LogRoomsA_SecureThievesSupplies(void) {', '/// Once Move pushes the crate aside')
        msgs = sorted(set(re.findall(r'MsgWeyard\w+', src)))
        run_c('''#include <assert.h>
enum {FLAG_VAULT_CRATE_MOVED, FLAG_VAULT_THIEVES_JAILED, FLAG_WEYARD_VAULT_SMOKE_SECURED};
enum {ACTOR_PARTY_LEADER, ITEM_SMOKE_BOMB=0xe2};
static int f[3], no, full, depth, adds, items, prompts, shows;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(!depth);depth++;}
static void Event_End(void){assert(depth==1);depth--;}
static void Event_SetMessageId(int m){(void)m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!a&&!v&&depth==1);}
static void Event_OpenMessage(int a,int v){assert(!a&&!v&&depth==1);prompts++;}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(!a&&!v&&depth==1);return no;}
static int PartyInventory_Add(int item){assert(item==ITEM_SMOKE_BOMB);adds++;if(full)return -1;items++;return 0;}
static void ItemDisplay_ShowItem(int item,int type){assert(item==ITEM_SMOKE_BOMB&&type==3);shows++;}
'''+ 'enum{'+','.join(msgs)+'};\n'+src+'''
int main(void){
for(int bits=0;bits<32;bits++){
 for(int i=0;i<3;i++){f[i]=!!(bits&(1<<i));}no=!!(bits&8);full=!!(bits&16);depth=adds=items=prompts=shows=0;
 int available=f[0]&&!f[1]&&!f[2], award=available&&!no&&!full, old=f[2];
 LogRoomsA_SecureThievesSupplies();assert(!depth&&prompts==available&&adds==(available&&!no)&&items==award&&shows==award&&f[2]==(old||award));
 no=full=0;LogRoomsA_SecureThievesSupplies();assert(!depth&&items==available&&shows==available&&f[2]==(old||available));
 LogRoomsA_SecureThievesSupplies();assert(items==available&&shows==available);
}
return 0;}
''')
    def test_inventory_removal_scope(self):
        s=(ROOT/'games/tbs/src/game/game/party.c').read_text()
        a=s.index('  count = 0;\n  for (i = 0; i < 4; i++) {',s.index('s32 BattleUnit_Set('))
        b=s.index('  if (index == ENEMY_ROW_SARAH)',a)
        run_c('''#include <assert.h>
#include <string.h>
enum{ENEMY_BANDIT=29, ITEM_SMOKE_BOMB=0xe2, ITEM_HERB=0xb4, FLAG_WEYARD_VAULT_SMOKE_SECURED, INVENTORY_SLOTS=15};
static int secured;static int GameFlag_Get(int f){assert(f==FLAG_WEYARD_VAULT_SMOKE_SECURED);return secured;}
static struct{int items[4],counts[4];} def,*enemy=&def;
static struct{int inventory[15];}u,*unit=&u;
static void build(int enemyId){int i,q,count;
'''+s[a:b]+'''}
int main(void){
for(int id=8;id<183;id++)for(secured=0;secured<2;secured++){
 memset(&u,0,sizeof(u));def.items[0]=ITEM_SMOKE_BOMB;def.items[1]=ITEM_HERB;def.counts[0]=1;def.counts[1]=1;build(id);
 int removed=id==ENEMY_BANDIT&&secured;assert(u.inventory[0]==(removed?ITEM_HERB:ITEM_SMOKE_BOMB));assert(u.inventory[1]==(removed?0:ITEM_HERB));assert(!u.inventory[2]);
}return 0;}
''')
    def test_item_formula_scope(self):
        s=(ROOT/'games/tbs/src/battle/battle/enemy_ai.c').read_text()
        a=s.index('        flags = itemAction->flags;')
        b=s.index('        request->parameter = 0;',a)
        run_c('''#include <assert.h>
enum {ENEMY_BANDIT=29, ENEMY_THIEF=30, ENEMY_ID_FIRST=8, ENEMY_ROW_SARAH=135, ABILITY_USABLE_IN_BATTLE=128, ABILITY_FORMULA_MASK=15};
static struct{int flags;} item,*itemAction=&item;
static struct{int id;} u,*unit=&u;
static int formula(int id,int f){int flags;unit->id=id;itemAction->flags=f;
'''+s[a:b]+'''return flags;}
int main(void){for(int id=0;id<311;id++){for(int f=0;f<256;f++){
 assert(formula(id,f)==(((id==29||id==30||id==143)&&(f&128))?(f&15):f));}}return 0;}
''')
    def test_crate_and_formation_scope(self):
        s=(ROOT/'games/tbs/src/scene/log_rooms_a.c').read_text()
        self.assertEqual(s.count('EVENT(LogRoomsA_SecureThievesSupplies)'),1)
        self.assertIn('TRIGGER_TALK, ACTOR_CRATE, IF_FLAG_SET(FLAG_VAULT_CRATE_MOVED)',s)
        body=section('log_rooms_a.c','static void LogRoomsA_CheckCrateMoved(void) {','/// In Vault\'s weapon and armor shop')
        self.assertIn('GameFlag_Set(FLAG_VAULT_CRATE_MOVED);',body)
        self.assertIn('Event_End();\n  if (GameFlag_Get(FLAG_VAULT_CRATE_MOVED))\n    LogRoomsA_SecureThievesSupplies();',body)
        s=(ROOT/'games/tbs/src/battle/formations.c').read_text().split('gFormations[] = {')[1].split('};')[0]
        rows=re.findall(r'\{(?:[^{}]|\{[^{}]*\})*\}',s)
        matches=[]
        for i,row in enumerate(rows):
            members=re.search(r'\.memberIds = \{([\d, ]+)\}',row)
            if members and set(map(int,members[1].split(','))) & {21,22}:
                matches.append(i)
        self.assertEqual(matches,[29,400]);self.assertIn('.memberIds = {21, 22, 22}',rows[29]);self.assertIn('.minimumCounts = {1, 1, 1}',rows[29]);self.assertIn('.maximumCounts = {1, 1, 1}',rows[29])
        self.assertIn('.memberIds = {22, 110, 112}',rows[400]);self.assertIn('.minimumCounts = {1, 1, 1}',rows[400]);self.assertIn('.maximumCounts = {1, 1, 1}',rows[400])
        self.assertEqual(s.count('.memberIds = {21, 22, 22}'),1)

if __name__=='__main__':unittest.main()
