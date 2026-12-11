#!/usr/bin/env python3
"""Pass 295 exact-source host tests; these do not certify emulator behavior."""
from pathlib import Path
import re, subprocess, tempfile, unittest
ROOT=Path(__file__).resolve().parents[2]
SC=ROOT/'games/tbs/src/scene'

def section(file,a,b):
    text=(SC/file).read_text();i=text.index(a);return text[i:text.index(b,i)]

def run_c(source):
    with tempfile.TemporaryDirectory() as td:
        f=Path(td)/'test.c'; exe=Path(td)/'test';f.write_text(source)
        # -I SC: scene-local .inc tables resolve as in the build (engine headers live elsewhere).
        subprocess.run(['cc','-std=c99','-Wall','-Werror','-I',str(SC),str(f),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)

class Pass295(unittest.TestCase):
    def test_tret_and_bridge_continuity(self):
        cure=section('kolima_forest_tree.c','  // The cure does not settle','  // Rejoin the party')
        bridge=section('kolima.c','  // The curse has lifted, but','  Kolima_RoadWarning(0);')
        messages=sorted(set(re.findall(r'MsgWeyard\w+',cure+bridge)))
        run_c('''#include <assert.h>
enum {ACTOR_GARET,ACTOR_IVAN,ACTOR_MIA,ACTOR_PARTY_LEADER,ACTOR_BRIDGE_VILLAGER};
enum {FLAG_KOLIMA_CURSE_LIFTED,FLAG_WEYARD_AJA_MCCOY_DEPARTED};
static int flags[2],msg,count,logbuf[10],speakers[10];
static int GameFlag_Get(int f){return flags[f];}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageThenWait(int a,int f,int w){(void)f;(void)w;logbuf[count]=msg;speakers[count++]=a;}
static void Kolima_RebuildSay(int a,int m){Event_SetMessageId(m);Event_ShowMessageThenWait(a,0,10);}
'''+'enum{'+','.join(messages)+'};\nstatic void cure(int includeMia){\n'+cure+'}\nstatic void bridge(void){\n'+bridge+'''}
int main(void){
for(int mia=0;mia<2;mia++){count=0;cure(mia);assert(count==3+mia);assert(speakers[0]==ACTOR_GARET&&speakers[1]==ACTOR_IVAN);assert(speakers[count-1]==ACTOR_PARTY_LEADER);if(mia)assert(speakers[2]==ACTOR_MIA);}
for(int cured=0;cured<2;cured++)for(int witnessed=0;witnessed<2;witnessed++){
flags[0]=cured;flags[1]=witnessed;count=0;bridge();assert(count==cured*(2+witnessed));if(cured){assert(logbuf[0]==MsgWeyardKolimaCureBridge);if(witnessed)assert(logbuf[1]==MsgWeyardKolimaCureAja);assert(logbuf[count-1]==MsgWeyardKolimaCureBridgeReply);}assert(flags[0]==cured&&flags[1]==witnessed);}
return 0;}
''')
    def test_wraith_victory_and_request(self):
        victory=section('umbral_rift.c','static s32 UmbralRift_KarisVictoryReturn','// Fractured worlds:')
        scene=section('umbral_rift.c','static void UmbralRift_SeeRitual(void) {','/// After the fight the Wraith')
        msgs=sorted(set(re.findall(r'MsgDarkRiftKaris\d+',scene)))
        run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef short s16;
static char SceneId_UmbralRitual;
#define UMBRAL_SCENE_IS(n) (gSaveBlock.sceneId==(s32)&SceneId_##n)
enum {UMBRAL_RITUAL_FROM_KARIS_BATTLE=1,FLAG_KEEP_PARTY_POSITION,FLAG_DARK_RIFT_KARIS_FOUGHT,FLAG_DARK_RIFT_KARIS_BEATEN,FLAG_LINK_BATTLE};
enum {ACTOR_RITUAL_KARIS,ACTOR_IVAN,ACTOR_GARET,ACTOR_MIA,ACTOR_PARTY_LEADER,ACTOR_SYSTEM_MAP=8,ENCOUNTER_ZONE_UMBRAL_KARIS=107,BATTLE_TYPE_SCRIPTED=1};
static struct{ s32 sceneId;int entrance,sequenceResult;s16 special,battleMusic;}gSaveBlock;
static struct{int encounter,mode;}field,*gFieldWork=&field;
static int flags[10],starts,ends,request_ok,requests,after,defeat,btype;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void UmbralRift_KarisSay(int m,int a){(void)m;(void)a;}
/* Round 93 (c003a39bad) ritual staging: camera framing and greeting, inside the event. */
#define PIXELS(v) (v)
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int s){(void)x;(void)y;(void)z;(void)s;assert(starts>ends);}
static void FieldCamera_WaitForArrival(void){assert(starts>ends);}
static void FieldCamera_FollowActor(int a,int s){(void)s;assert(a==ACTOR_PARTY_LEADER&&starts>ends);}
static void UmbralRift_RitualGreeting(void){assert(starts>ends);}
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==107&&i==0);requests++;field.encounter=request_ok?390:44;gSaveBlock.special=99;gSaveBlock.battleMusic=99;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_UmbralRitual&&e==1);after++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==1);btype++;}
'''+'enum{'+','.join(msgs)+'};\n'+victory+scene+'''
int main(void){int results[]={-1,0,1,999};
for(int same=0;same<2;same++)for(int ent=0;ent<2;ent++)for(int r=0;r<4;r++)for(int keep=0;keep<2;keep++)for(int fought=0;fought<2;fought++)for(int beaten=0;beaten<2;beaten++){
 gSaveBlock.sceneId=same?(s32)&SceneId_UmbralRitual:0;gSaveBlock.entrance=ent;gSaveBlock.sequenceResult=results[r];flags[FLAG_KEEP_PARTY_POSITION]=keep;flags[FLAG_DARK_RIFT_KARIS_FOUGHT]=fought;flags[FLAG_DARK_RIFT_KARIS_BEATEN]=beaten;
 int v=same&&ent==1&&results[r]==1&&!keep&&fought&&!beaten;assert(!!UmbralRift_KarisVictoryReturn()==v);assert(!!UmbralRift_KarisRewardAvailable()==(same&&(beaten||v)));}
memset(flags,0,sizeof(flags));field.mode=ACTOR_SYSTEM_MAP;field.encounter=0;gSaveBlock.special=12;gSaveBlock.battleMusic=15;
gSaveBlock.sequenceResult=999;request_ok=0;UmbralRift_SeeRitual();assert(gSaveBlock.sequenceResult==999&&!flags[FLAG_DARK_RIFT_KARIS_FOUGHT]&&!field.encounter&&gSaveBlock.special==12&&gSaveBlock.battleMusic==15&&!after&&!defeat&&!btype);
request_ok=1;UmbralRift_SeeRitual();assert(gSaveBlock.sequenceResult==0&&flags[FLAG_DARK_RIFT_KARIS_FOUGHT]&&field.encounter==390&&after==1&&defeat==1&&btype==1&&requests==2);UmbralRift_SeeRitual();assert(requests==2&&starts==ends);
return 0;}
''')
        pre=section('umbral_rift.c','static struct Trigger sUmbralRitualTriggers[]','static struct Trigger sUmbralRitualRewardTriggers[]')
        post=section('umbral_rift.c','static struct Trigger sUmbralRitualRewardTriggers[]','#define UMBRAL_IN_RITUAL')
        self.assertNotIn('EXAMINE_CHEST',pre)
        self.assertIn('FLAG_CHEST_UMBRAL_RITUAL',post)
        # Round 67 (dbafb734b7, with evidence) awards the Kikuichimonji for the Wraith instead of the Mystery Blade.
        self.assertIn('FIND_ITEM(ITEM_KIKUICHIMONJI)',post)
        self.assertNotIn('FIND_ITEM(ITEM_MYSTERY_BLADE)',post)
        self.assertNotIn('UmbralRift_SeeRitual',post)

if __name__=='__main__':unittest.main()
