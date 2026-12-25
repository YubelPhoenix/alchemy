"""Exact-source checks for the two Veilrest interiors and supply transaction."""
import re, unittest
from test_pass295_continuity import ROOT,SC,section,run_c
from test_pass358_mournhollow import reachable,adjacent,viewer

class Pass375(unittest.TestCase):
 def test_reward(self):
  code=section('gaol.c','static void VeilrestFamilyTalk(void) {','static void VeilrestTamTalk(void)')+'\n'+section('gaol.c','static void VeilrestProvisionerTalk(void) {','static const struct SceneEntrance veilrestFamilyHomeEntrances')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+)',code)))
  run_c('''#include <assert.h>
enum{ACTOR_FIRST_PLACED,ITEM_NUT};
enum{ACTOR_VEILREST_MOTHER=ACTOR_FIRST_PLACED,ACTOR_VEILREST_NESSA=ACTOR_FIRST_PLACED+1,ACTOR_VEILREST_TAM=ACTOR_FIRST_PLACED+2};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
static int f[32],depth,full,attempts,items,last,actors,reunions;
static int Actor_GetById(int actor){return (actors>>actor)&1;}
static void VeilrestFamilyReunion(void){reunions++;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void BlackmereSay(int a,int m){assert(a==ACTOR_FIRST_PLACED);last=m;}
static void FieldMessage_Show(int m,int v){assert(v==1);last=m;}
static int PartyInventory_Add(int i){assert(i==ITEM_NUT);attempts++;if(full)return -1;items++;return 0;}
'''+code+'''
int main(void){VeilrestFamilyTalk();assert(last==MsgWeyardVeilrestFamilyBefore);VeilrestProvisionerTalk();assert(!attempts&&!items&&!depth&&last==MsgWeyardVeilrestProvisionNeed);
 f[FLAG_VEILREST_HERB_GIVEN]=1;VeilrestFamilyTalk();assert(last==MsgWeyardVeilrestFamilyAfter);full=1;VeilrestProvisionerTalk();assert(attempts==1&&!items&&!f[FLAG_VEILREST_ROAD_SUPPLIES]&&last==MsgWeyardVeilrestProvisionFull);full=0;VeilrestProvisionerTalk();assert(attempts==2&&items==1&&f[FLAG_VEILREST_ROAD_SUPPLIES]);VeilrestProvisionerTalk();assert(attempts==2&&items==1&&!depth&&last==MsgWeyardVeilrestProvisionRepeat);
 for(int state=0;state<8;state++)for(int presence=0;presence<8;presence++){
  f[FLAG_VEILREST_HERB_GIVEN]=state&1;f[FLAG_MOURNHOLLOW_TAM_ACCOUNT]=(state>>1)&1;f[FLAG_MOURNHOLLOW_REUNITED]=(state>>2)&1;actors=presence;reunions=0;
  VeilrestFamilyTalk();assert(!depth);assert(reunions==((state==3)&&((presence&6)==6)));
  if(!reunions)assert(last==((state&4)?MsgMournhollowReunionMotherAfter:(state&1)?MsgWeyardVeilrestFamilyAfter:MsgWeyardVeilrestFamilyBefore));
 }
 return 0;}
''')
