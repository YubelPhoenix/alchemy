"""Static source and compiled callback checks; native verification still required."""
import re,sys,itertools
from collections import deque
from pathlib import Path
from test_pass295_continuity import ROOT,run_c
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab

SCENE=(ROOT/'games/tbs/src/scene/forbidden_sanctum.inc').read_text()

def test_rite_order_and_reload():
    body=SCENE[SCENE.index('static void ForbiddenSanctum_ApplySeal'):SCENE.index('static void ForbiddenSanctum_Respond')]
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;typedef short s16;
enum{FLAG_FORBIDDEN_FROST,FLAG_FORBIDDEN_GROWTH,FLAG_FORBIDDEN_MOVE,FLAG_FORBIDDEN_OPEN};
static int f[4],copied,visual[4],lamps[4];
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void GameFlag_Clear(int x){f[x]=0;}
static void MapGrid_CopyMetatileCellsRect(int x,int y,int w,int h,int dx,int dy){
if(w==2){assert(h==1&&dx==23&&dy==12);assert(x==(f[3]?122:120)&&y==100);copied++;}
else if(w==1){int i=x-(x<100?96:100);int dst[4]={20,21,26,27};assert(h==1&&y==0&&dy==11&&i>=0&&i<4&&dx==dst[i]);lamps[i]=x<100;assert(lamps[i]==(f[3]||f[i]));}
else{int i=(x-96)/6;assert(w==3&&h==3&&y==100&&i>=0&&i<4);assert(dx==(i%2?37:9)&&dy==(i<2?27:16));visual[i]=((x-96)%6)==3;assert(visual[i]==(f[3]||f[i]));}}
'''+body+'''
int main(void){for(int m=0;m<16;m++){for(int i=0;i<4;i++)f[i]=(m>>i)&1;ForbiddenSanctum_ApplyCircles();for(int i=0;i<4;i++)assert(lamps[i]==(f[3]||f[i]));}
for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){
memset(f,0,sizeof(f));copied=0;ForbiddenSanctum_ApplySeal();assert(copied==1);ForbiddenSanctum_Cast(a);ForbiddenSanctum_Cast(b);ForbiddenSanctum_Cast(c);ForbiddenSanctum_Cast(d);
assert(f[3]==(a==0&&b==1&&c==2&&d==3));
if(f[3]){assert(copied==2);ForbiddenSanctum_Cast(2);assert(f[3]&&copied==2);ForbiddenSanctum_ApplySeal();assert(copied==3);}
else{for(int j=0;j<4;j++)GameFlag_Clear(j);for(int j=0;j<4;j++)assert(ForbiddenSanctum_Cast(j)==1);assert(f[3]);}}
return 0;}
''')

def test_guardian_result_and_reward():
    body=SCENE[SCENE.index('static void ForbiddenSanctum_Initialize'):SCENE.index('static const struct SceneEntrance')]
    names=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef intptr_t s32;typedef short s16;
enum{FLAG_FORBIDDEN_PENDING,FLAG_FORBIDDEN_OPEN,FLAG_FORBIDDEN_WON,FLAG_FORBIDDEN_REWARD,FLAG_NO_ENCOUNTERS_IN_AREA,FLAG_RETREAT_BLOCKED,FLAG_KEEP_PARTY_POSITION,FLAG_LINK_BATTLE};
enum{MUS_UMBRAL_RIFT,ITEM_PSY_CRYSTAL,ACTOR_SYSTEM_MAP,ACTOR_PARTY_LEADER,ENCOUNTER_ZONE_FORBIDDEN_SANCTUM,FORMATION_FORBIDDEN_SANCTUM_GUARDIAN,BATTLE_TYPE_SCRIPTED};
'''+ 'enum{'+','.join(names)+'};\n'+'''
static char SceneId_ForbiddenSanctum;
static int f[8],full,granted,depth,requested,choice,accept;
static struct{int entrance,sequenceResult,special,battleMusic;}gSaveBlock;
static struct{int encounter,mode;}work,*gFieldWork=&work;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}static void GameFlag_Clear(int x){f[x]=0;}
static void ForbiddenSanctum_ApplySeal(void){}static void ForbiddenSanctum_ApplyCircles(void){}static void Sound_PlaySong(int x){(void)x;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static void FieldMessage_Show(int m,int w){(void)m;assert(w==1);}static void Event_SetMessageId(int m){(void)m;}static void Event_OpenMessage(int a,int b){(void)a;(void)b;}
static int PartyInventory_Add(int item){assert(item==ITEM_PSY_CRYSTAL);if(full)return -1;granted++;return 0;}
static int Event_AskYesNoWithActorAnimation(int a,int b){(void)a;(void)b;return choice;}
static void Field_RequestBattleFromEncounterTable(int z,int s){assert(z==ENCOUNTER_ZONE_FORBIDDEN_SANCTUM&&s==0);requested++;work.encounter=accept?FORMATION_FORBIDDEN_SANCTUM_GUARDIAN:999;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_ForbiddenSanctum&&e==2);}static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);}static void Battle_SetType(int x){assert(x==BATTLE_TYPE_SCRIPTED);}
'''+body+'''
int main(void){for(int pending=0;pending<2;pending++)for(int open=0;open<2;open++)for(int keep=0;keep<2;keep++)for(int e=0;e<3;e++)for(int r=-1;r<3;r++){
memset(f,0,sizeof(f));f[0]=pending;f[1]=open;f[6]=keep;gSaveBlock.entrance=e;gSaveBlock.sequenceResult=r;ForbiddenSanctum_Initialize();assert(f[2]==(pending&&open&&!keep&&e==2&&r==1));assert(!f[0]);}
memset(f,0,sizeof(f));f[1]=1;work.mode=ACTOR_SYSTEM_MAP;choice=1;ForbiddenSanctum_Archive();assert(!requested&&!f[0]);choice=0;accept=0;ForbiddenSanctum_Archive();assert(requested==1&&!work.encounter&&!f[0]);accept=1;ForbiddenSanctum_Archive();assert(requested==2&&f[0]&&gSaveBlock.sequenceResult==0);gSaveBlock.entrance=2;gSaveBlock.sequenceResult=1;ForbiddenSanctum_Initialize();assert(f[2]);full=1;ForbiddenSanctum_Archive();assert(!f[3]&&!granted);full=0;ForbiddenSanctum_Archive();ForbiddenSanctum_Archive();assert(f[3]&&granted==1&&!depth);return 0;}
''')

def flood(floor,start):
    reached={start};todo=deque([start])
    while todo:
        x,y=todo.popleft()
        for p in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]:
            if p in floor and p not in reached:reached.add(p);todo.append(p)
    return reached

def test_map_gate_and_entrance():
    s=mapfab.Source.get('fab_forbidden_sanctum'); floor={(x,y) for y in range(42) for x in range(48) if s.cell(0,x,y)[1] in (0,1,50,51,52)}
    gate={(23,12),(24,12)};actors={(10,28),(38,28),(10,17)};floor-=actors
    open_reach=flood(floor,(23,39)); closed_reach=flood(floor-gate,(23,39))
    assert {(23,41),(24,41),(23,34),(38,17)}<=closed_reach
    assert (23,5) not in closed_reach and (23,6) not in closed_reach
    assert (23,5) in open_reach and (23,6) in open_reach
    assert all(s.cell(0,x,12)[1]==255 for x in (20,21))
    assert all(s.cell(0,x,19)[1]==0 for x in (23,24))
    for x,y in actors:assert {(x-1,y),(x+1,y),(x,y-1),(x,y+1)} & closed_reach
    parent=mapfab.Source.get('map_192'); assert parent.cell(0,26,3)[1]==2 and parent.cell(0,26,4)[1]==0 and parent.cell(0,14,9)[1]==0
    assert 'SCENE_EXIT(2, ForbiddenSanctum, ENTRANCE_DEFAULT)' in (ROOT/'games/tbs/src/scene/umbral_rift.c').read_text()

def test_veilrest_patient_reachable_and_existing_caregiver_preserved():
    s=mapfab.Source.get('map_editor_veilrestinfirmary'); floor={(x,y) for y in range(18) for x in range(20) if s.cell(0,x,y)[1] in (0,1)}-{(6,12),(11,11)}
    seen=flood(floor,(10,16));assert (7,12) in seen and (11,12) in seen and (10,17) in seen
    text=(ROOT/'games/tbs/src/scene/gaol.c').read_text();assert 'EVENT(VeilrestCaregiver)' in text and 'IF_FLAG_SET(FLAG_VEILREST_HERB_GIVEN),MSGNO(MsgWeyardVeilrestPatientAfter)' in text

def test_message_and_flag_reservations():
    po=(ROOT/'games/tbs/text/en.po').read_text();ids=re.findall(r'^msgid "(\d+)"$',po,re.M)
    reserved = [12987, 12988, 12989, 12990, 12998, 12999, 13000, 13001, 13002, 13003, 13004, 13005, 13006, 13007]
    assert all(ids.count(str(n))==1 for n in reserved)
    for m in re.finditer(r'msgctxt "MsgWeyard(?:Sanctum|VeilrestPatient)\w*"\nmsgid "(\d+)"\nmsgstr "(.*?)"',po):
        text=m[2];assert all(len(line)<=27 for page in re.split(r'\{page_break\}',text) for line in re.sub(r'\{[^}]+\}','',page).split('\\n'))
    flags=(ROOT/'games/tbs/include/flags.h').read_text();values=[int(n,16) for n in re.findall(r'#define\s+FLAG_\w+\s+0x([0-9a-fA-F]+)',flags)]
    assert all(values.count(n)==1 for n in range(0xce0,0xce7))


def test_native_rite_art_strips_preserve_collision_and_examine():
    s=mapfab.Source.get('fab_forbidden_sanctum'); cells=s.d['cells']
    for i,(cx,cy) in enumerate(((10,28),(38,28),(10,17),(38,17))):
        different=0
        for y in range(3):
            for x in range(3):
                off=cells[(100+y)*128+96+i*6+x]; on=cells[(100+y)*128+99+i*6+x]
                live=s.cell(0,cx+x-1,cy+y-1)
                assert off==live and off[1:]==on[1:]
                different+=off[0]!=on[0]
        assert different>=5
    assert s.cell(0,38,17)[1]==52
    assert s.labels[1]=='Field_FabForbiddenSanctum_Palette'
