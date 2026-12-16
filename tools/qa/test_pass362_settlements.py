"""Exact-source quest state tests and native map/scene wiring checks."""
import re,unittest
from test_pass295_continuity import ROOT,SC,section,run_c
from test_pass358_mournhollow import reachable,adjacent,viewer
class Pass362(unittest.TestCase):
 def test_quest_transactions(self):
  code=section('gaol.c','static void ParishKeeper(void) {','static void parishMenderHomeTalk(void) {')+section('altin.c','static void Altin_RemnantsSupplies(void) {','static void Altin_TalkToRecoveredMiner(void) {')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
#include <string.h>
enum{ACTOR_PARTY_LEADER,ACTOR_FIRST_PLACED,ACTOR_MAN_WATERS_SUBSIDED,ITEM_VIAL,ITEM_HERB,ITEM_SMOKE_BOMB};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[256],depth,choice,full,herbs,adds,attempts,removes,asks,last;
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void BlackmereSay(int a,int m){assert(a==ACTOR_PARTY_LEADER||a==ACTOR_FIRST_PLACED);last=m;}
static void FieldMessage_Show(int m,int v){assert(v==1);last=m;}
static void Event_SetMessageId(int m){last=m;}static void Event_OpenMessage(int a,int v){assert(a==ACTOR_FIRST_PLACED&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);asks++;return choice;}
static int PartyInventory_Add(int i){assert(i==ITEM_VIAL||i==ITEM_SMOKE_BOMB);attempts++;if(full)return -1;adds++;return 0;}
static int PartyInventory_GiveItem(int i,int unused){assert(i==ITEM_SMOKE_BOMB&&!unused);return PartyInventory_Add(i);}
static int PartyInventory_FindMember(int i){assert(i==ITEM_HERB);return herbs?0:-1;}
static void PartyInventory_Remove(int i){assert(i==ITEM_HERB&&herbs>0);herbs--;removes++;}
static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_MAN_WATERS_SUBSIDED&&!v);}
'''+code+'''
int main(void){for(int mask=0;mask<4;mask++){
 memset(f,0,sizeof(f));depth=asks=adds=attempts=0;full=1;choice=1;
 f[FLAG_PARISH_WITNESS]=!!(mask&1);f[FLAG_PARISH_PETITION]=!!(mask&2);
 ParishKeeper();assert(asks==(mask==3)&&!attempts&&!f[FLAG_PARISH_HEARING]);
 choice=0;ParishKeeper();assert(f[FLAG_PARISH_HEARING]==(mask==3)&&!f[FLAG_PARISH_REWARD]&&attempts==(mask==3));
 full=0;ParishKeeper();ParishKeeper();assert(adds==(mask==3)&&f[FLAG_PARISH_REWARD]==(mask==3)&&!depth);
 }for(int h=0;h<2;h++){memset(f,0,sizeof(f));herbs=h;removes=0;choice=1;VeilrestCaregiver();assert(!removes&&!f[FLAG_VEILREST_HERB_GIVEN]);choice=0;VeilrestCaregiver();VeilrestCaregiver();assert(removes==h&&f[FLAG_VEILREST_HERB_GIVEN]==h&&!depth);}
 memset(f,0,sizeof(f));adds=attempts=0;Altin_RemnantsSupplies();assert(!attempts);f[FLAG_WEYARD_ALTIN_REMNANTS_CLEARED]=1;full=1;Altin_RemnantsSupplies();assert(attempts==1&&!adds&&!f[FLAG_WEYARD_ALTIN_ROUTE_SUPPLIES]);full=0;Altin_RemnantsSupplies();Altin_RemnantsSupplies();assert(attempts==2&&adds==1&&f[FLAG_WEYARD_ALTIN_ROUTE_SUPPLIES]);return 0;}
''')
 def test_scene_routes(self):
  p=viewer.Project(ROOT);code=(SC/'gaol.c').read_text();s=(ROOT/'games/tbs/src/field/scenes.s').read_text();world=(SC/'world_map.c').read_text()
  for i,name,start,door,beh,actors in [(230,'ForsakenParish',(17,29),(17,9),2,[(12,16)]),(231,'ForsakenParishHall',(15,17),(15,18),1,[(12,8),(14,11)]),(232,'Veilrest',(16,28),(17,10),2,[(12,14)]),(233,'VeilrestInfirmary',(10,16),(10,17),1,[(11,11)])]:
   d=p.load(i);r=reachable(d,start);self.assertEqual(d['cells'][door[1]*128+door[0]][1],beh);self.assertTrue(adjacent(door,r));self.assertTrue(all(a in r and adjacent(a,r) for a in actors));self.assertRegex(s,rf'scene {name}, 0x468, .* 0x{i:x}');self.assertIn(f'GAOL_IS({name})',code);self.assertNotIn(f', {name}, 1)',world)
  for outer,inner in [('ForsakenParish','ForsakenParishHall'),('Veilrest','VeilrestInfirmary')]:
   self.assertIn(f'SCENE_EXITS({outer}),SCENE_EXIT(2,{inner},1)',code);self.assertIn(f'SCENE_EXITS({inner}),SCENE_EXIT(1,{outer},2)',code)
if __name__=='__main__':unittest.main()
