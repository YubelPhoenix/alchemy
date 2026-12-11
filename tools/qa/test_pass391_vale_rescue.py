"""Vale rescue candidate: exact-source result gating and optional gift retry."""
import re
import unittest
from pathlib import Path
from test_pass295_continuity import section, run_c
ROOT = Path(__file__).resolve().parents[2]

class ValeRescue(unittest.TestCase):
    def test_exact_victory_flags(self):
        s = (ROOT / 'games/tbs/src/overworld/overworld/sequence_manager.c').read_text()
        a = s.index('  if (GameFlag_GetFar(FLAG_WEYARD_VALE_FIRST_PENDING))')
        b = s.index('  // The party must be whole', a)
        run_c('''#include <assert.h>
enum {FLAG_WEYARD_VALE_FIRST_PENDING,FLAG_WEYARD_VALE_SECOND_PENDING,FLAG_CHILDHOOD,FLAG_VALE_STORM_FIRST_MONSTER_FOUGHT,FLAG_VALE_STORM_SECOND_MONSTER_FOUGHT};
static int f[5];
static int GameFlag_GetFar(int i){return f[i];}
static void GameFlag_ClearFar(int i){f[i]=0;}
static void GameFlag_SetFar(int i){f[i]=1;}
static void resolve(int result){
'''+s[a:b]+'''}
int main(void){
int results[]={-1,0,1,2,3,999};
for(int bits=0;bits<32;bits++)for(int k=0;k<6;k++){
 for(int i=0;i<5;i++){f[i]=!!(bits&(1<<i));}
 int first=f[3]||(f[0]&&f[2]&&results[k]==1),second=f[4]||(f[1]&&f[2]&&results[k]==1);
 resolve(results[k]);assert(!f[0]&&!f[1]&&f[3]==first&&f[4]==second);
 resolve(1);assert(f[3]==first&&f[4]==second);
}return 0;}
''')
    def test_gift_retry(self):
        s = section('vale_kradens_cottage.c','static s32 ValeKradensCottage_OfferRescueGift(void) {','static void ValeKradensCottage_TalkToBoyByTheFence(void) {')
        names = sorted(set(re.findall(r'MsgWeyard\w+',s)))
        run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_VALE_THREE_YEARS_LATER,FLAG_WEYARD_VALE_SURVIVOR_RESCUED,FLAG_WEYARD_VALE_SURVIVOR_REWARD};
enum{ACTOR_PARTY_LEADER,ACTOR_BOY_BY_THE_FENCE,FACING_NORTH,ITEM_PADDED_GLOVES=0x7f};
static int f[3], no, full, items, depth, asks;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(!depth);depth++;}
static void Event_End(void){assert(depth==1);depth--;}
static void Actor_FaceActor(int a,int b,int c){(void)a;(void)b;(void)c;}
static void Actor_FaceDirection(int a,int b,int c){(void)a;(void)b;(void)c;}
static void Event_SetMessageId(int m){(void)m;}
static void Event_ShowMessageAndWait(int a,int b){(void)a;(void)b;assert(depth==1);}
static void Event_OpenMessage(int a,int b){(void)a;(void)b;assert(depth==1);}
static int Event_AskYesNoWithActorAnimation(int a,int b){(void)a;(void)b;asks++;return no;}
static int PartyInventory_Add(int i){assert(i==ITEM_PADDED_GLOVES);if(full)return -1;items++;return 0;}
static void ItemDisplay_ShowItem(int i,int t){assert(i==ITEM_PADDED_GLOVES&&t==3);}
'''+ 'enum{'+','.join(names)+'};\n'+s+'''
int main(void){for(int bits=0;bits<32;bits++){
 for(int i=0;i<3;i++){f[i]=!!(bits&(1<<i));} no=!!(bits&8);full=!!(bits&16);depth=asks=items=0;
 int available=f[0]&&f[1]&&!f[2],award=available&&!no&&!full,old=f[2];
 assert(ValeKradensCottage_OfferRescueGift()==available);assert(!depth&&asks==available&&items==award&&f[2]==(old||award));
 no=full=0;ValeKradensCottage_OfferRescueGift();assert(items==available&&f[2]==(old||available));
 assert(!ValeKradensCottage_OfferRescueGift()&&items==available&&!depth);
}return 0;}
''')
    def test_scope_and_rescue_branch(self):
        s=section('vale_kradens_cottage.c','static void ValeKradensCottage_TalkToRockslideSurvivor(void) {','/// In Vale on the stormy night, a monster attacks by the broken fence.')
        self.assertIn('returned && (!GameFlag_Get(FLAG_VALE_STORM_FIRST_MONSTER_FOUGHT) ||',s)
        self.assertIn('!GameFlag_Get(FLAG_VALE_STORM_SECOND_MONSTER_FOUGHT)',s)
        self.assertIn('if (!returned && Event_AskYesNoWithActorAnimation(0, 0) == 0)',s)
        self.assertIn('GameFlag_Set(FLAG_VALE_ROCKSLIDE_SURVIVOR_ESCAPED);\n        GameFlag_Set(FLAG_WEYARD_VALE_SURVIVOR_RESCUED);',s)
        s=(ROOT/'games/tbs/src/scene/vale_kradens_cottage.c').read_text()
        for name,slot in [('First',0),('Second',1)]:
            body=s.split('static void ValeKradensCottage_Fight'+name+'Monster(void) {')[1].split('\n}')[0]
            self.assertIn(f'ENCOUNTER_ZONE_SCRIPTED_VALE_VAULT, {slot}',body)
            self.assertIn(f'if (work->encounter == {slot+1})',body)
            self.assertIn('FLAG_WEYARD_VALE_'+name.upper()+'_PENDING',body)
            self.assertNotIn('GameFlag_Set(FLAG_VALE_STORM_'+name.upper()+'_MONSTER_FOUGHT)',body)
        self.assertIn('if (ValeKradensCottage_OfferRescueGift())\n    return;',s)

if __name__=='__main__':unittest.main()
