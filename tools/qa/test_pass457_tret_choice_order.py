"""Exact-source tests for independent clue acquisition and water-use battle entry."""
import re
from test_pass295_continuity import section, run_c


def test_independent_clues_and_water_gate():
    p = 'kolima_forest_tree.c'
    pending = section(p, 'static s32 KolimaForestTree_RootsPending(void) {', 'static void KolimaForestTree_RootBattleReturn')
    laurel = section(p, 'static void KolimaForestTree_ReadLaurelThoughts(void) {', '/// Kolima Forest')
    tret = section(p, 'static void KolimaForestTree_ReadTretThoughts(void) {', '/// Kolima Forest')
    water = section(p, 'static void KolimaForestTree_UseHermesWater(void) {', '/// Tret\'s wrathful side repels')
    source = pending + laurel + tret + water
    ids = sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)', source)))
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum{'''+','.join(ids)+'''};
static int f[64], msg, starts, ends, restores, rejects, battles;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void GameFlag_Clear(int x){f[x]=0;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void Event_ShowMessageAndWait(int a,int v){(void)a;(void)v;}
static void Field_EndBusyAndReveal(void){}
static void KolimaForestTree_RestoreTret(void){restores++;}
static void KolimaForestTree_RejectHermesWater(void){rejects++;}
static void KolimaForestTree_DefendRoots(void){battles++;}
'''+source+'''
int main(void){
for(int order=0;order<2;order++){
 memset(f,0,sizeof(f)); f[FLAG_TRET_DEFEATED]=1;f[FLAG_WEYARD_TRET_ROOTS_PENDING]=1;
 if(order){KolimaForestTree_ReadTretThoughts();assert(f[FLAG_WEYARD_TRET_ROOTS_HEARD]&&!f[FLAG_WEYARD_TRET_LAUREL_HEARD]);assert(msg==MsgWeyardTretRootsThought);KolimaForestTree_ReadLaurelThoughts();assert(msg==MsgWeyardTretLaurelAfterRoots);}
 else {KolimaForestTree_ReadLaurelThoughts();assert(f[FLAG_WEYARD_TRET_LAUREL_HEARD]&&!f[FLAG_WEYARD_TRET_ROOTS_HEARD]);assert(msg==MsgWeyardTretLaurelThought);KolimaForestTree_ReadTretThoughts();assert(msg==MsgWeyardTretRootsThought);}
 assert(f[FLAG_WEYARD_TRET_LAUREL_HEARD]&&f[FLAG_WEYARD_TRET_ROOTS_HEARD]);
 KolimaForestTree_ReadTretThoughts();assert(msg==MsgWeyardTretRootsTactics&&f[FLAG_WEYARD_TRET_ROOTS_HEARD]);
}
for(int defeated=0;defeated<2;defeated++)for(int pending=0;pending<2;pending++)for(int cured=0;cured<2;cured++)for(int l=0;l<2;l++)for(int r=0;r<2;r++){
 memset(f,0,sizeof(f));restores=rejects=battles=0;
 f[FLAG_TRET_DEFEATED]=defeated;f[FLAG_WEYARD_TRET_ROOTS_PENDING]=pending;f[FLAG_KOLIMA_CURSE_LIFTED]=cured;f[FLAG_WEYARD_TRET_LAUREL_HEARD]=l;f[FLAG_WEYARD_TRET_ROOTS_HEARD]=r;
 KolimaForestTree_UseHermesWater();
 assert(rejects==!defeated);assert(battles==(defeated&&pending&&!cured&&l&&r));assert(restores==(defeated&&(!pending||cured)));
 assert(f[FLAG_WEYARD_TRET_ROOTS_PENDING]==pending&&f[FLAG_KOLIMA_CURSE_LIFTED]==cured);
}
memset(f,0,sizeof(f)); f[FLAG_TRET_DEFEATED]=1;f[FLAG_WEYARD_TRET_ROOTS_CONFIRM]=1;
restores=rejects=battles=0; KolimaForestTree_UseHermesWater();
assert(!restores&&!rejects&&!battles&&msg==MsgWeyardTretConfirmHint&&f[FLAG_WEYARD_TRET_ROOTS_CONFIRM]);
KolimaForestTree_ReadTretThoughts();assert(f[FLAG_WEYARD_TRET_ROOTS_CONFIRM]);
KolimaForestTree_ReadLaurelThoughts();assert(!f[FLAG_WEYARD_TRET_ROOTS_CONFIRM]&&msg==MsgWeyardTretConfirmLaurel);
KolimaForestTree_UseHermesWater();assert(restores==1&&!battles);
assert(starts==ends);return 0;}
''')


def test_laurel_spoken_guidance_preserves_mind_read_gate():
    pending = section('kolima_forest_tree.c', 'static s32 KolimaForestTree_RootsPending(void) {', 'static s32 KolimaForestTree_RootHint')
    talk = section('kolima_forest_tree.c', '  if (GameFlag_Get(FLAG_KOLIMA_CURSE_LIFTED) != 0) {', '  } else if (Event_GetFlag(FLAG_MET_LAUREL) != 0) {')
    ids = sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+)', pending + talk)))
    run_c('''#include <assert.h>
typedef int s32;
enum{'''+','.join(ids)+'''};
static int flags[32],msg,speaker;
static int GameFlag_Get(int x){return flags[x];}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){(void)v;speaker=a;}
'''+pending+'''static void cue(void){
'''+talk+'''  } else {msg=-1;}
}
int main(void){
for(int mask=0;mask<64;mask++){
 int f[]={FLAG_KOLIMA_CURSE_LIFTED,FLAG_TRET_DEFEATED,FLAG_WEYARD_TRET_ROOTS_PENDING,FLAG_WEYARD_TRET_ROOTS_CONFIRM,FLAG_WEYARD_TRET_LAUREL_HEARD,FLAG_WEYARD_TRET_ROOTS_HEARD};
 for(int i=0;i<6;i++)flags[f[i]]=(mask>>i)&1;
 int cured=mask&1,defeated=mask&2,pending=mask&4,confirm=mask&8,laurel=mask&16,roots=mask&32;
 msg=-1;speaker=-1;cue();
 if(cured){assert(msg==MsgKolimaForestKolimaAlive&&speaker==ACTOR_LAUREL);}
 else if(defeated&&pending){assert(msg==(laurel?MsgWeyardTretLaurelReminder:MsgWeyardTretLaurelCannotSpeak)&&speaker==ACTOR_LAUREL);}
 else if(defeated&&confirm){assert(msg==MsgWeyardTretConfirmHint&&speaker==ACTOR_PARTY_LEADER);}
 else if(defeated&&laurel&&roots){assert(msg==MsgWeyardTretConfirmLaurel&&speaker==ACTOR_LAUREL);}
 else {assert(msg==-1);}
 for(int i=0;i<6;i++)assert(flags[f[i]]==((mask>>i)&1));
}return 0;}
''')
