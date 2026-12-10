"""Exact-source engine-double regression for Ash Jenna's Vale encounter."""
from test_pass295_continuity import section, run_c


def test_ash_vale_start_and_return():
    start = section('vale.c', 'static void Vale_TalkToAshJenna(void) {', '/// Back from Ash Jenna\'s battle in Vale')
    gate = section('vale.c', '  // A stale pending flag is not a victory', '  // Old test saves')
    run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;typedef short s16;
static char SceneId_Vale;
enum{FLAG_DARK_ASH_VALE_PENDING,FLAG_DARK_ASH_VALE_FOUGHT,FLAG_KEEP_PARTY_POSITION,FLAG_LINK_BATTLE,FLAG_DARK_ASH_JENNA_SPEAKING};
enum{ACTOR_PARTY_LEADER,ACTOR_SYSTEM_MAP=8,MsgDarkAshValeGreet,ENCOUNTER_ZONE_SCRIPTED_MIA_MENARDI=105,VALE_FROM_ASH_JENNA=18,BATTLE_TYPE_SCRIPTED=1,TRANSITION_WINDOW=2,WINDOW_TRANSITION_BARS=3,MsgWeyardAshValeChoice=20,MsgWeyardAshValeRefusal,ACTOR_ASH_JENNA_AFTER_KALAY};
#define SPEAKER_WINDOW_BOTTOM_BAND 0xc000
#define SPEAKER_PORTRAIT_RIGHT 0x2000
#define SPEAKER_PORTRAIT_LEFT 0x1000
#define SCENE_TRANSITION(a,b) ((a)*16+(b))
static int f[5],choice,starts,ends,request,after,defeat,type,formation,aftermath;
static struct{int entrance,sequenceResult; s16 special,battleMusic;}gSaveBlock;
static struct{int encounter,mode,transition;}field,*gFieldWork=&field;
static int GameFlag_Get(int a){return f[a];}
static void GameFlag_Set(int a){f[a]=1;}
static void GameFlag_Clear(int a){f[a]=0;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Vale_AshJennaFrame(void){}
static void FieldCamera_FollowActor(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);}
static void Event_SetMessageId(int m){assert(m==MsgDarkAshValeGreet||m==MsgWeyardAshValeChoice||m==MsgWeyardAshValeRefusal); }
static void Event_OpenMessage(int a,int v){assert(a==(ACTOR_ASH_JENNA_AFTER_KALAY|SPEAKER_WINDOW_BOTTOM_BAND|SPEAKER_PORTRAIT_LEFT)&&!v&&f[4]);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);return choice;}
static void Vale_AshJennaSays(void){f[4]=0;}
static void Event_ShowMessageThenWait(int a,int v,int t){assert(a==(ACTOR_PARTY_LEADER|SPEAKER_WINDOW_BOTTOM_BAND|SPEAKER_PORTRAIT_LEFT)&&!v&&t==2);}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==105&&i==4);request++;field.encounter=formation;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_Vale&&e==18);after++;}
static void Event_SetDefeatDestination(s32 s,int e){assert(s==(s32)&SceneId_Vale&&e==18);defeat++;}
static void Battle_SetType(int t){assert(t==1);type++;}
static void Vale_AshJennaAftermath(void){aftermath++;f[0]=0;f[1]=1;}
'''+start+'\nstatic void gate(void){\n'+gate+'''}
int main(void){
for(int bits=0;bits<8;bits++)for(int entry=0;entry<2;entry++)for(int r=-1;r<5;r++){
 for(int i=0;i<3;i++)f[i]=(bits>>i)&1;
 gSaveBlock.entrance=entry?18:5;gSaveBlock.sequenceResult=r;aftermath=0;
 int win=(bits&1)&&!(bits&6)&&entry&&r==1;
 gate();assert(!f[0]);assert(f[1]==(!!(bits&2)||win));assert(aftermath==win);
}
for(int bits=0;bits<32;bits++)for(int ok=0;ok<2;ok++)for(choice=0;choice<2;choice++){
 f[0]=bits&1;f[1]=!!(bits&2);f[2]=0;f[3]=!!(bits&4);
 field.mode=(bits&8)?0:ACTOR_SYSTEM_MAP;field.encounter=(bits&16)?400:0;
 gSaveBlock.special=7;gSaveBlock.battleMusic=8;gSaveBlock.sequenceResult=3;
 starts=ends=request=after=defeat=type=0;formation=ok?386:999;
 Vale_TalkToAshJenna();int run=!bits,attempt=run&&!choice,win=attempt&&ok;
 assert(starts==ends&&starts==run&&request==attempt&&f[4]==0);assert(after==win&&defeat==win&&type==win);
 assert(f[0]==(!!(bits&1)||win));assert(f[1]==!!(bits&2));
 assert(gSaveBlock.sequenceResult==(win?0:3));assert(gSaveBlock.special==(win?99:7));assert(gSaveBlock.battleMusic==(win?99:8));
 assert(field.encounter==(win?386:(bits&16)?400:0));
}return 0;}
''')


def test_ash_vale_saved_anchor_and_visibility():
    gate = section('vale.c', '  // In the after-Kalay actor set, hide the optional Vale superboss', '  // A stale pending flag')
    run_c(r'''#include <assert.h>
#include <stddef.h>
#define PIXELS(x) (x)
enum {FLAG_KALAY_REACHED,FLAG_COLOSSO_OVER,FLAG_DARK_ASH_VALE_FOUGHT,ACTOR_ASH_JENNA_AFTER_KALAY=22};
struct Actor { struct {int fixed;} x,z; };
static struct Actor ash;
static struct Actor *actor;
static int f[3],writes,has_actor;
static int GameFlag_Get(int id){return f[id];}
static struct Actor *Actor_Get(int id){assert(id==22);return has_actor?&ash:NULL;}
static void Actor_SetPosition(int id,int x,int z){assert(id==22);writes++;ash.x.fixed=x;ash.z.fixed=z;}
static void initialize(void){'''+gate+r'''}
int main(void){for(int bits=0;bits<8;bits++)for(int present=0;present<2;present++)for(int old=0;old<2;old++){
for(int i=0;i<3;i++){f[i]=!!(bits&(1<<i));}has_actor=present;writes=0;ash.x.fixed=old?400:440;ash.z.fixed=old?800:808;
initialize();int hide=f[0]&&!f[1],migrate=f[0]&&f[1]&&!f[2]&&present&&old;
assert(writes==hide+migrate);assert(ash.x.fixed==(hide?0:migrate?440:old?400:440));assert(ash.z.fixed==(hide?0:migrate?808:old?800:808));}
return 0;}''')
