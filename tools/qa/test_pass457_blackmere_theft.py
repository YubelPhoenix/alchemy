"""Exact scene-code host tests; native movement and save acceptance are separate."""
import re, json, subprocess
from pathlib import Path
from test_pass295_continuity import ROOT,SC,section,run_c
from test_pass457_xian_aftercare import entries

def test_actual_scene_debit_and_resolution():
    arrival=section('gaol.c','static s32 BlackmereTheftResolved','/* Both independent accounts are needed.')
    talk=section('gaol.c','static void BlackmereTheftTalk(void) {','/* The family hears only')
    # The scene code is exercised verbatim, not a separate Python reimplementation.
    code=arrival+talk
    names=sorted(set(re.findall(r'(?:FLAG_BLACKMERE_\w+|FLAG_KEEP_PARTY_POSITION|MsgWeyard\w+)',code)))
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum{ACTOR_FIRST_PLACED=8,ACTOR_PARTY_LEADER=0,ACTOR_GARET=1,GARET=1,EMOTE_IN_FRONT=256,EMOTE_WINCE=2,SPEAKER_WINDOW_ABOVE=0x4000};
#define FLAG_IN_PARTY(x) (x)
#define BLACKMERE_THIEF 13
#define BLACKMERE_HOME_THIEF 9
enum{unused_flag=15,'''+','.join(names)+'''};
static int f[256],start,end,choice,adjust,exists,actor,walks,last,speaker;
static struct{int entrance,coins,leaderActorId;}gSaveBlock;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static int GameFlag_GetByte(int x){return f[x];}static void GameFlag_SetByte(int x,int v){f[x]=v;}
static int Actor_GetById(int x){return x==13?exists:x==gSaveBlock.leaderActorId;}
static void Actor_ReleaseById(int x){assert(x==13);exists=0;}
static void Event_Start(void){assert(start==end);start++;}static void Event_End(void){end++;}
static void MapGrid_CenterOnFollowedPoint(void){}static void WaitFrames(int x){(void)x;}
static void Event_StartScreenTransition(void){}static void Event_WaitTransitionFrames(void){}
static void Actor_SetSpeed(int a,int s,int c){assert(a==13&&s>0&&c>0);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(a==13&&x>0&&z>0);walks++;}
static void Actor_ShowEmote(int a,int e,int t){assert(a==gSaveBlock.leaderActorId&&e&&t);}
static void Party_AdjustCoins(int x){adjust++;gSaveBlock.coins+=x;assert(gSaveBlock.coins>=0&&gSaveBlock.coins<=999999);}
static void BlackmereSay(int a,int m){speaker=a&0xfff;last=m;}
static void FieldMessage_Show(int m,int a){(void)a;last=m;}
static void Event_SetMessageId(int m){last=m;}
static void Event_OpenMessage(int a,int b){(void)b;assert(a==9);}
static int Event_AskYesNoWithActorAnimation(int a,int b){(void)b;assert(a==gSaveBlock.leaderActorId);actor=a;return choice;}
'''+(ROOT/'games/tbs/include/blackmere_theft.h').read_text()+code+'''
static void reset(int purse){memset(f,0,sizeof(f));start=end=choice=adjust=actor=walks=last=speaker=0;exists=1;gSaveBlock.entrance=1;gSaveBlock.coins=purse;gSaveBlock.leaderActorId=2;}
int main(void){
for(int p=0;p<=125;p++)for(int g=0;g<2;g++)for(int keep=0;keep<2;keep++){
 reset(p);f[GARET]=g;f[FLAG_KEEP_PARTY_POSITION]=keep;BlackmereTheftArrival();
 int a=p<50?p:50;assert(start==end);assert(gSaveBlock.coins==p-(keep?0:a));assert(f[FLAG_BLACKMERE_THEFT_SEEN]==!keep);assert(adjust==!keep);assert(!exists);assert(walks==5*!keep);
 if(!keep){assert(f[FLAG_BLACKMERE_THEFT_AMOUNT]==a);assert(speaker==(g?ACTOR_GARET:BLACKMERE_THIEF));BlackmereTheftArrival();assert(adjust==1&&gSaveBlock.coins==p-a);}
}
reset(80);exists=0;BlackmereTheftArrival();assert(!adjust&&!start);
for(int w=0;w<2;w++)for(int s=0;s<2;s++)for(int c=0;c<2;c++)for(int q=0;q<2;q++)for(int amt=0;amt<=50;amt++){
 reset(100);f[FLAG_BLACKMERE_THEFT_SEEN]=1;f[FLAG_BLACKMERE_THEFT_AMOUNT]=amt;f[FLAG_BLACKMERE_THEFT_WITNESS]=w;f[FLAG_BLACKMERE_THEFT_SLIP]=s;f[FLAG_BLACKMERE_THEFT_CORROBORATED]=c;choice=q;
 BlackmereTheftTalk();int ok=w&&s&&c;assert(f[FLAG_BLACKMERE_THEFT_RECLAIMED]==(ok&&!q));assert(f[FLAG_BLACKMERE_THEFT_MERCY]==(ok&&q));assert(gSaveBlock.coins==100+(ok&&!q?amt:0));assert(!f[FLAG_BLACKMERE_RATIONS_RECONCILED]);assert(start==end);assert(!!BlackmereTheftResolved()==ok);
 if(ok){int prev=gSaveBlock.coins;BlackmereTheftTalk();assert(gSaveBlock.coins==prev);assert(adjust==!q);}
}
reset(999990);f[FLAG_BLACKMERE_THEFT_SEEN]=f[FLAG_BLACKMERE_THEFT_WITNESS]=f[FLAG_BLACKMERE_THEFT_SLIP]=f[FLAG_BLACKMERE_THEFT_CORROBORATED]=1;f[FLAG_BLACKMERE_THEFT_AMOUNT]=50;BlackmereTheftTalk();assert(!BlackmereTheftResolved()&&!adjust&&last==MsgWeyardBlackmereTheftCap);gSaveBlock.coins=999949;BlackmereTheftTalk();assert(gSaveBlock.coins==999999&&BlackmereTheftResolved()&&adjust==1);
return 0;}
''')

def test_native_route_and_examine_cell():
    # Raw editor cells are the actual encoded native terrain input.
    def grid(name):
        return [r.split() for r in (ROOT/f'games/tbs/src/map/map_editor_{name}/map.txt').read_text().splitlines()[1:]]
    g=grid('blackmere')
    for x,z in [(232,312),(232,344),(232,352),(216,352),(216,360),(88,360),(88,344)]+[(x,360) for x in range(88,217,16)]:
        assert g[z//16][x//16].split(':')[1]=='0',(x,z)
    h=grid('blackmere_familyhome'); assert h[9][9].split(':')[1]=='0';assert h[10][10].split(':')[1]=='32';assert h[8][12].split(':')[1]=='0';assert h[8][9].split(':')[1]=='0'
    old=subprocess.check_output(['git','show','e9ab36ac1b:games/tbs/src/map/map_editor_blackmere_familyhome/map.txt'],cwd=ROOT,text=True).splitlines()[1:]
    changed=[(x,y) for y,(a,b) in enumerate(zip(old,h)) for x,(a,b) in enumerate(zip(a.split(),b)) if a!=b];assert changed==[(10,10)]

def test_registry_and_reserved_byte():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','e9ab36ac1b:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());m=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());add={a['id'] for a in m['additions']}
    for i in range(12800,12834):
        k=str(i);assert k not in old and k in add and new[k][0].startswith('MsgWeyardBlackmereTheft')
    flags=(ROOT/'games/tbs/include/flags.h').read_text()
    for name,val in re.findall(r'#define\s+(FLAG_\w+)\s+(0x[0-9a-fA-F]+)',flags):
        if 0xb60<=int(val,16)<=0xb6d:assert name.startswith('FLAG_BLACKMERE_THEFT_')

def test_thief_uses_same_native_child_at_both_locations():
    s=(SC/'gaol.c').read_text()
    for flag in ('FLAG_BLACKMERE_THEFT_SEEN','IF_FLAG_SET(FLAG_BLACKMERE_THEFT_SEEN)'):
        assert f'{{SPRITE_BOY_WITH_FAIR_HAIR,{flag},MOVEMENT_TYPE_STAND' in s
    assert 'SPRITE_YOUNG_MAN_WITH_BLUE_HAIR,FLAG_BLACKMERE_THEFT_SEEN' not in s
    assert 'SPRITE_YOUNG_MAN_WITH_BLUE_HAIR,IF_FLAG_SET(FLAG_BLACKMERE_THEFT_SEEN)' not in s


def test_family_siblings_react_to_actual_aid_and_independent_audit():
    s=(SC/'gaol.c').read_text()
    code=section('gaol.c','static void BlackmereFamilyChildTalk(', 'static void BlackmereBrotherTalk(')
    run_c('''#include <assert.h>
typedef int s32;
enum{FLAG_BLACKMERE_RATIONS_RECONCILED,FLAG_BLACKMERE_THEFT_MERCY,FLAG_BLACKMERE_THEFT_AMOUNT};
static int f[3],speaker,last,events;
static int GameFlag_Get(int x){return f[x];}static int GameFlag_GetByte(int x){return f[x];}
static void Event_Start(void){assert(!events);events++;}static void Event_End(void){assert(events==1);events--;}
static void BlackmereSay(int a,int m){speaker=a;last=m;}
'''+code+'''
int main(void){for(int audit=0;audit<2;audit++)for(int mercy=0;mercy<2;mercy++)for(int amount=0;amount<=50;amount++){
 f[0]=audit;f[1]=mercy;f[2]=amount;
 BlackmereFamilyChildTalk(10,100,101,102);assert(speaker==10&&last==(audit?102:mercy&&amount?101:100)&&events==0);
 BlackmereFamilyChildTalk(11,103,104,105);assert(speaker==11&&last==(audit?105:mercy&&amount?104:103)&&events==0);
 assert(f[0]==audit&&f[1]==mercy&&f[2]==amount);
}return 0;}
''')
    for child in ('BROTHER','SISTER'):
        t=[line for line in s.splitlines() if 'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),BLACKMERE_FAMILY_'+child in line]
        assert len(t)==2 and 'FLAG_BLACKMERE_RATIONS_RECONCILED' in t[0] and 'CONDITION_ALWAYS' in t[1]
    h=[row.split() for row in (ROOT/'games/tbs/src/map/map_editor_blackmere_familyhome/map.txt').read_text().splitlines()[1:]]
    for x,z in [(104,152),(232,152),(136,152),(200,160),(152,216)]: assert h[z//16][x//16].split(':')[1]=='0'
