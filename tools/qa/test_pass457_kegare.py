"""Exact-source host tests for Kegare's battle transaction and return count."""
import unittest
from test_pass295_continuity import section, run_c

class KegareBattle(unittest.TestCase):
    def test_request_transaction(self):
        code=section('lalivero.c','  // Only a confirmed request for the single-enemy campaign formation','  // A defeat goes to the restart point')
        run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;typedef short s16;
static char SceneId_Lalivero;
enum{ACTOR_SYSTEM_MAP=2,FLAG_LINK_BATTLE=0,FLAG_DARK_KEGARE_FOUGHT=1,FLAG_DARK_KEGARE_PENDING=2,ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI=7,FORMATION_KEGARE_CAMPAIGN=394,ENTRANCE_FROM_KEGARE=92,TRANSITION_WINDOW=1,WINDOW_TRANSITION_BARS=2};
#define SCENE_TRANSITION(a,b) ((a)+(b))
static struct{int encounter,transition,mode;}fw,*gFieldWork=&fw;
static struct{int sequenceResult;s16 special,battleMusic;}gSaveBlock;
static int flags[3],valid,ends,requests,dests;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_End(void){ends++;}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==7&&i==2);requests++;fw.encounter=valid?394:12;gSaveBlock.special=55;gSaveBlock.battleMusic=22;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_Lalivero&&e==92);dests++;}
static void request(void){s16 oldSpecial,oldMusic;
'''+code+'''}
int main(void){for(int mode=0;mode<5;mode++)for(valid=0;valid<2;valid++){
flags[0]=mode==3;flags[1]=flags[2]=0;ends=requests=dests=0;fw.encounter=mode==1?33:0;fw.mode=mode==2?1:2;fw.transition=9;gSaveBlock.sequenceResult=8;gSaveBlock.special=12;gSaveBlock.battleMusic=15;
request();int allowed=mode==0||mode==4;int success=allowed&&valid;assert(requests==allowed&&dests==success&&ends==!success);assert(flags[1]==success&&flags[2]==success);assert(fw.encounter==(success?394:mode==1?33:0));assert(fw.transition==(success?3:9));assert(gSaveBlock.sequenceResult==(success?0:8));assert(gSaveBlock.special==(success?55:12));assert(gSaveBlock.battleMusic==(success?22:15));}return 0;}
''')
    def test_victory_exact_count(self):
        code=section('lalivero.c','  if (GameFlag_Get(FLAG_DARK_KEGARE_PENDING) &&\n      GameFlag_Get(FLAG_DARK_KEGARE_FOUGHT)','  if (GameFlag_Get(FLAG_COLOSSO_OVER)) {\n    Actor_SetPosition')
        run_c('''#include <assert.h>
enum{FLAG_DARK_KEGARE_PENDING,FLAG_DARK_KEGARE_FOUGHT,FLAG_COLOSSO_OVER,FLAG_KEEP_PARTY_POSITION,FLAG_DARK_KEGARE_BEATEN,FLAG_DARK_KEGARE_WON,ENTRANCE_FROM_KEGARE=92};
static int flags[6],aftermath;static struct{int entrance,sequenceResult;}gSaveBlock;
static int GameFlag_Get(int f){return flags[f];}static void GameFlag_Set(int f){flags[f]=1;}static void GameFlag_Clear(int f){flags[f]=0;}static void Lalivero_KegareAftermath(void){aftermath++;}
static void setup(void){
'''+code+'''}
int main(void){int counts[]={-1,0,1,2,999};for(int mask=0;mask<32;mask++)for(int i=0;i<5;i++){
for(int f=0;f<4;f++)flags[f]=(mask>>f)&1;flags[4]=flags[5]=aftermath=0;gSaveBlock.entrance=mask&16?92:0;gSaveBlock.sequenceResult=counts[i];
int win=(mask&7)==7&&!(mask&8)&&(mask&16)&&counts[i]==1;win=!!win;setup();assert(aftermath==win&&flags[4]==win&&flags[5]==win&&!flags[0]);if(!win)assert(!flags[1]);}return 0;}
'''.replace('for(int f=0;f<4;f++)flags[f]=(mask>>f)&1;','for(int f=0;f<4;f++){flags[f]=(mask>>f)&1;}'))

if __name__=='__main__':unittest.main()
