"""Compile shared Sarah start/return guards; exercise stage and rejected request matrix."""
from test_pass295_continuity import ROOT, run_c


def test_shared_battle_state():
    s=(ROOT/'games/tbs/include/sarah_fight.h').read_text()
    guards=s[s.index('#define SARAH_PENDING_AT'):s.index('/// She turns')]
    run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;typedef short s16;
enum{FLAG_DARK_SARAH_PENDING,FLAG_DARK_SARAH_STAGE_BIT0,FLAG_DARK_SARAH_STAGE_BIT1,FLAG_KEEP_PARTY_POSITION,FLAG_LINK_BATTLE};
enum{ACTOR_SYSTEM_MAP=1,ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI=105,TRANSITION_WINDOW=2,WINDOW_TRANSITION_BARS=3,BATTLE_TYPE_SCRIPTED=1};
#define SCENE_TRANSITION(a,b) ((a)*16+(b))
static char scene;
static struct{int entrance,sequenceResult,special,battleMusic;}gSaveBlock;
static struct{int encounter,mode,transition;}field,*gFieldWork=&field;
static int flags[5],request,formation,after,defeat,type;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Clear(int f){flags[f]=0;}
static void GameFlag_Set(int f){flags[f]=1;}
static void Field_RequestBattleFromEncounterTable(int z,int slot){assert(z==105&&slot==1);request++;field.encounter=formation;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&scene&&e==93);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==1);type++;}
'''+guards+'''
static void start(int stage){SARAH_START_BATTLE(stage,scene);}
int main(void){
for(int stage=0;stage<4;stage++)for(int scenario=0;scenario<5;scenario++){
for(int i=0;i<5;i++){flags[i]=0;}request=after=defeat=type=0;
formation=scenario==1?999:383;field.encounter=scenario==2?500:0;field.mode=scenario==3?0:1;flags[FLAG_LINK_BATTLE]=scenario==4;
gSaveBlock.special=7;gSaveBlock.battleMusic=8;gSaveBlock.sequenceResult=999;start(stage);
int ok=scenario==0;assert(flags[FLAG_DARK_SARAH_PENDING]==ok);assert(after==ok&&defeat==ok&&type==ok);
assert(request==(scenario<2));assert(field.encounter==(ok?383:scenario==2?500:0));assert(gSaveBlock.special==(ok?99:7));assert(gSaveBlock.battleMusic==(ok?99:8));assert(gSaveBlock.sequenceResult==(ok?0:999));
if(ok)for(int other=0;other<4;other++)assert(SARAH_PENDING_AT(other)==(other==stage));
}
int values[]={-1,0,1,2,999};for(int i=0;i<5;i++)for(int e=0;e<2;e++)for(int k=0;k<2;k++){
gSaveBlock.sequenceResult=values[i];gSaveBlock.entrance=e?93:0;flags[FLAG_KEEP_PARTY_POSITION]=k;assert(SARAH_WON_RETURN()==(values[i]==1&&e&&!k));}
return 0;}
''')


def test_every_town_uses_shared_return():
    for i,city in enumerate(('Vault','Kalay','Tolbi','Lalivero')):
        s=(ROOT/f'games/tbs/src/scene/{city.lower()}.c').read_text()
        assert f'SARAH_START_BATTLE({i}, SceneId_{city})' in s
        assert s.count('{SARAH_RETURN_ENTRANCE, CONDITION_ALWAYS')==1
        assert 'SARAH_AFTERMATH_BY(' in s
