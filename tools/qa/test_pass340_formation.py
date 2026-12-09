"""Formation table capacity and experimental Lamakan encounter contracts."""
from pathlib import Path
import re,unittest
from test_pass295_continuity import ROOT, SC, section, run_c
T=ROOT/'games/tbs'
class FormationBounds(unittest.TestCase):
 def test_limit_covers_all_table_rows(self):
  table=(T/'src/battle/formations.c').read_text().split('gFormations[] = {',1)[1].split('};',1)[0]
  # Count only top-level initializers, not nested arrays or comments.
  table=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/','',table)
  depth=count=0
  for c in table:
   if c=='{':
    if depth==0: count+=1
    depth+=1
   elif c=='}':depth-=1
  self.assertEqual(depth,0)
  header=(T/'include/heart_campaign.h').read_text()
  b=(T/'src/battle/battle/formation.c').read_text()
  name=re.search(r'#define FORMATION_COUNT \((FORMATION_\w+) \+ 1\)',b).group(1)
  self.assertEqual(int(re.search(r'#define '+name+r' (\d+)',header).group(1))+1,count)
  self.assertGreaterEqual(count,412)  # preserve dungeon formations and Altin supply guard; exact upper bound checked above
  self.assertEqual(b.count('recordId >= FORMATION_COUNT'),2)
 def test_preview_not_armed_by_game(self):
  t=(SC/'lamakan_desert.c').read_text()
  self.assertNotIn('GameFlag_Set(FLAG_LAMAKAN_SENTINEL_PREVIEW)',t)
  self.assertIn('EVENT(LamakanDesert_ExamineUpperTrace)',t)
  self.assertIn('Event_SetDefeatDestination(-1,-1)',t)
 def test_guardian_route_and_return(self):
  body=section('lamakan_desert.c','static void LamakanDesert_ExamineUpperTrace(void) {','static void LamakanDesert_RecordUpperTrace(void) {')
  ret=section('lamakan_desert.c','    if (GameFlag_Get(FLAG_LAMAKAN_SENTINEL_PENDING)','    LamakanDesert_UpdateSurveyMarker();')
  flags=sorted(set(re.findall(r'FLAG_\w+',body+ret)))
  run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef int16_t s16;
static char SceneId_LamakanDesertCave;
enum{ACTOR_PARTY_LEADER,ACTOR_SYSTEM_MAP,MsgWeyardLamakanSentinelChoice,ENCOUNTER_ZONE_DUNE_SENTINEL,FORMATION_DUNE_SENTINEL=404,LAMAKAN_CAVE_AFTER_TRAIL_GUARD=97,BATTLE_TYPE_SCRIPTED};
'''+ 'enum{'+','.join(flags)+',N};\n'+'''
static int f[N],choice,request,recorded,start,end,dest,defeat,type,valid,pending=1;
static struct{int encounter,mode;}fw,*gFieldWork=&fw;
static struct{s32 sceneId;int special,battleMusic,entrance,sequenceResult;}gSaveBlock;
static int GameFlag_Get(int a){return f[a];}
static void GameFlag_Set(int a){f[a]=1;}
static void GameFlag_Clear(int a){f[a]=0;}
static void LamakanDesert_RecordUpperTrace(void){recorded++;}
static int LamakanDesert_UpperTracePending(void){return pending;}
static void Event_Start(void){start++;}static void Event_End(void){end++;}
static void Event_SetMessageId(int m){assert(m==MsgWeyardLamakanSentinelChoice);}
static void Event_OpenMessage(int a,int b){assert(!a&&!b);}
static int Event_AskYesNoWithActorAnimation(int a,int b){assert(!a&&!b);return choice;}
static void Field_RequestBattleFromEncounterTable(int a,int b){assert(a==ENCOUNTER_ZONE_DUNE_SENTINEL&&!b);request++;fw.encounter=valid?FORMATION_DUNE_SENTINEL:12;gSaveBlock.special=55;gSaveBlock.battleMusic=66;}
static void Event_SetAfterBattleDestination(s32 a,int b){assert(a==(s32)&SceneId_LamakanDesertCave&&b==97);dest++;}
static void Event_SetDefeatDestination(int a,int b){assert(a==-1&&b==-1);defeat++;}
static void Battle_SetType(int a){assert(a==BATTLE_TYPE_SCRIPTED);type++;}
'''+body+'''\nstatic void battle_return(void){\n'''+ret+'''}
int main(void){
 gSaveBlock.sceneId=(s32)&SceneId_LamakanDesertCave;fw.mode=ACTOR_SYSTEM_MAP;
 LamakanDesert_ExamineUpperTrace();assert(recorded==1&&!request);
 f[FLAG_LAMAKAN_SENTINEL_PREVIEW]=1;f[FLAG_LAMAKAN_SURVEY_PREVIEW]=1;f[FLAG_LAMAKAN_UPPER_TRACE_FOUND]=1;
 choice=1;LamakanDesert_ExamineUpperTrace();assert(!request&&start==end);
 choice=0;gSaveBlock.special=7;gSaveBlock.battleMusic=8;LamakanDesert_ExamineUpperTrace();assert(request==1&&!fw.encounter&&gSaveBlock.special==7&&gSaveBlock.battleMusic==8&&!f[FLAG_LAMAKAN_SENTINEL_PENDING]);
 valid=1;LamakanDesert_ExamineUpperTrace();assert(request==2&&dest==1&&defeat==1&&type==1&&f[FLAG_LAMAKAN_SENTINEL_PENDING]&&start==end);
 for(int p=0;p<2;p++)for(int s=0;s<2;s++)for(int keep=0;keep<2;keep++)for(int e=0;e<2;e++)for(int r=-1;r<3;r++){
 f[FLAG_LAMAKAN_SENTINEL_PENDING]=1;f[FLAG_LAMAKAN_SENTINEL_CLEARED]=0;f[FLAG_LAMAKAN_SENTINEL_PREVIEW]=p;f[FLAG_LAMAKAN_SURVEY_PREVIEW]=s;f[FLAG_KEEP_PARTY_POSITION]=keep;gSaveBlock.entrance=e?97:1;gSaveBlock.sequenceResult=r;battle_return();assert(!f[FLAG_LAMAKAN_SENTINEL_PENDING]);assert(f[FLAG_LAMAKAN_SENTINEL_CLEARED]==(p&&s&&!keep&&e&&r==1));}
 f[FLAG_LAMAKAN_SENTINEL_PREVIEW]=1;f[FLAG_LAMAKAN_SENTINEL_CLEARED]=1;LamakanDesert_ExamineUpperTrace();assert(recorded==2);return 0;}
''')
if __name__=='__main__':unittest.main()
