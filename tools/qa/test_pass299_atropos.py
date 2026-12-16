"""Exact-source host regression for Atropos request and aftermath."""
import unittest
from test_pass295_continuity import section, run_c, ROOT

class Atropos(unittest.TestCase):
 def test_request_and_return(self):
  req=section('umbral_rift.c','  // Zone 108 slot 0','  Event_End();\n}\n\n/// Only called')
  ret=section('umbral_rift.c','      if (GameFlag_Get(FLAG_DARK_ATROPOS_BEATEN) == 0) {','    } else Sound_PlaySong')
  self.assertIn('.enemies = {391,', (ROOT/'games/tbs/src/overworld/encounter_zones.c').read_text().split('// 108:')[1].split('// 109:')[0])
  run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;typedef short s16;
enum{FLAG_DARK_ATROPOS_PENDING,FLAG_DARK_ATROPOS_BEATEN,FLAG_KEEP_PARTY_POSITION,ENCOUNTER_ZONE_HARMEL_ATROPOS=108,HARMEL_CHAPEL_FROM_ATROPOS=1,BATTLE_TYPE_SCRIPTED=1};
static char SceneId_HarmelChapel;
static struct{int encounter;}field,*gFieldWork=&field;
static struct{s16 special,battleMusic;int entrance,sequenceResult;}gSaveBlock;
static int flags[3],valid,ends,after,defeat,btype,victory;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==108&&i==0);field.encounter=valid?391:44;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_End(void){ends++;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_HarmelChapel&&e==1);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==1);btype++;}
static void UmbralRift_AtroposAftermath(void){victory++;}
static void request(void){s16 oldSpecial,oldMusic;
'''+req+'''Event_End();}
static void result(void){'''+ret+'''}
int main(void){
for(int ok=0;ok<2;ok++){valid=ok;ends=after=defeat=btype=flags[0]=0;gSaveBlock.special=12;gSaveBlock.battleMusic=15;gSaveBlock.sequenceResult=1;request();assert(ends==1&&after==ok&&defeat==ok&&btype==ok&&flags[0]==ok);assert(field.encounter==(ok?391:0));assert(gSaveBlock.special==(ok?99:12)&&gSaveBlock.battleMusic==(ok?99:15));assert(gSaveBlock.sequenceResult==(ok?0:1));}
int results[]={-1,0,1,999};
for(int beaten=0;beaten<2;beaten++)for(int pending=0;pending<2;pending++)for(int keep=0;keep<2;keep++)for(int ent=0;ent<2;ent++)for(int r=0;r<4;r++){
flags[0]=pending;flags[1]=beaten;flags[2]=keep;gSaveBlock.entrance=ent;gSaveBlock.sequenceResult=results[r];victory=0;result();int v=!beaten&&pending&&!keep&&ent&&results[r]==1;assert(victory==v);assert(flags[0]==(beaten?pending:v));assert(flags[1]==beaten&&flags[2]==keep);}
return 0;}
''')
