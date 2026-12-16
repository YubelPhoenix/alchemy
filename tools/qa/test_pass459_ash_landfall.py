"""Exact-source landfall event gates, portrait lifecycle and earned inquiry isolation."""
import re, json, subprocess
from test_pass295_continuity import ROOT, section, run_c
from test_pass457_xian_aftercare import entries, validate


def test_decoy_lifecycle():
    body=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_AshLandfallDecoy(void) {','// A party that chose Ash Jenna')
    flags=sorted(set(re.findall(r'FLAG_\w+',body)))
    messages=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
#include <string.h>
#define PIXELS(x) (x)
#define SPEAKER_WINDOW_BOTTOM_BAND 0xc000
#define ANIM_SHAKE_HEAD 5
#define FACING_NORTH 6
#define SPEAKER_PORTRAIT_LEFT 0x1000
#define SPEAKER_PORTRAIT_RIGHT 0x2000
#define SPRITE_COLOR_NORMAL 0
#define EMOTE_IN_FRONT 1
#define EMOTE_QUESTION 2
enum{ACTOR_DOCKS_ASH_DECOY,ACTOR_PARTY_LEADER,ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP};
'''+ 'enum{'+','.join(flags)+',COUNT};\nenum{'+','.join(messages)+'};\n'+'''
static int f[COUNT],present,ins,outs,position,faces,emotes,msg,n,log[8],voice[8],actor[8],writes,waits,shakes,turns,camera;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;if(x==FLAG_WEYARD_ASH_DOCKS_DECOY)writes++;}
static void GameFlag_Clear(int x){assert(x==FLAG_DARK_ASH_JENNA_SPEAKING);f[x]=0;}
static int Actor_GetById(int a){assert(a==ACTOR_DOCKS_ASH_DECOY);return present;}
static void Actor_SetPosition(int a,int x,int z){assert(a==ACTOR_DOCKS_ASH_DECOY);assert((x==360&&z==296)||(x==-64&&z==-64));position=x;}
static void Actor_FaceActor(int a,int b,int c){assert((c==0||c==8)&&a!=b);faces++;}
static void Actor_ShowEmote(int a,int e,int frames){assert(a==ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP&&e==3&&frames==0);emotes++;}
static void Actor_ConfigureSpriteColor(int a,int c){assert(a==ACTOR_DOCKS_ASH_DECOY&&c==SPRITE_COLOR_NORMAL);}
static void AshWarp_In(int a){assert(a==ACTOR_DOCKS_ASH_DECOY&&position==360&&camera==2);ins++;}
static void AshWarp_Out(int a){assert(a==ACTOR_DOCKS_ASH_DECOY&&position==360&&!f[FLAG_DARK_ASH_JENNA_SPEAKING]);outs++;}
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int glide){assert(x==360&&y==-1&&z==344&&glide==1&&!camera);camera=1;}
static void FieldCamera_WaitForArrival(void){assert(camera==1&&!ins);camera=2;}
static void Event_WaitFrames(int f){assert(f>0&&camera==2);waits++;}
static void Actor_SetAnimationAndWait(int a,int k){assert(a==ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP&&k==ANIM_SHAKE_HEAD&&n==1);shakes++;}
static void Actor_FaceDirection(int a,int d,int f){assert(a==ACTOR_DOCKS_ASH_DECOY&&d==FACING_NORTH&&f==8&&n==4);turns++;}
static void FieldCamera_FollowActor(int a,int keep){assert(a==ACTOR_PARTY_LEADER&&keep==1);}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){assert(!b&&n<8);if(n<4)assert((a&0xc000)==0xc000);actor[n]=a&0xfff;voice[n]=f[FLAG_DARK_ASH_JENNA_SPEAKING];log[n++]=msg;}
'''+body+'''
int main(void){for(int bits=0;bits<(1<<COUNT);bits++)for(present=0;present<2;present++){
 for(int i=0;i<COUNT;i++)f[i]=(bits>>i)&1;
 if(f[FLAG_DARK_ASH_JENNA_SPEAKING])continue;
 int initial[COUNT];memcpy(initial,f,sizeof(f));
 int eligible=present&&f[FLAG_TOLBI_SHIP_REACHED_TOLBI]&&f[FLAG_DARK_FINALE_DONE]&&f[FLAG_WEYARD_CAMPAIGN_SEARCH_DECIDED]&&!f[FLAG_COLOSSO_OVER]&&!f[FLAG_WEYARD_ASH_DOCKS_DECOY]&&!f[FLAG_WEYARD_DOCK_RUMOR_SOURCE]&&!f[FLAG_WEYARD_DOCK_RUMOR_WITNESS];
 int earned=f[FLAG_WEYARD_ASH_CAVE_DETOUR]&&f[FLAG_WEYARD_LAMAKAN_SURVEY_RECORDED]&&f[FLAG_LAMAKAN_UPPER_TRACE_RECORDED];
 n=ins=outs=faces=emotes=writes=position=waits=shakes=turns=camera=0;KalayTolbiDocks_AshLandfallDecoy();
 assert(ins==eligible&&outs==eligible&&writes==eligible&&n==eligible*(4+!earned)&&emotes==eligible);
 if(eligible){assert(position==-64&&faces==9&&shakes==1&&turns==1&&waits==6&&camera==2);assert(log[0]==MsgWeyardAshDockBait&&log[1]==MsgWeyardAshDockWitnessResists&&log[2]==MsgWeyardAshDockIsaac&&log[3]==MsgWeyardAshDockThreat);assert(voice[0]&&!voice[1]&&!voice[2]&&voice[3]);assert(actor[0]==ACTOR_DOCKS_ASH_DECOY&&actor[1]==ACTOR_MAN_HEARING_OF_THE_SCARY_TRIP&&actor[2]==ACTOR_PARTY_LEADER&&actor[3]==ACTOR_DOCKS_ASH_DECOY);if(!earned)assert(log[4]==MsgWeyardAshDockResolve&&!voice[4]);}
 for(int i=0;i<COUNT;i++)assert(f[i]==(initial[i]||(i==FLAG_WEYARD_ASH_DOCKS_DECOY&&eligible)));
 n=ins=outs=writes=0;KalayTolbiDocks_AshLandfallDecoy();assert(!n&&!ins&&!outs&&!writes);
}return 0;}''')


def test_order_and_registered_text():
    s=(ROOT/'games/tbs/src/scene/kalay_tolbi_docks.c').read_text()
    greet=section('kalay_tolbi_docks.c','static void KalayTolbiDocks_GreetArrivals(void) {','/// Selects each scene\'s events')
    assert greet.index('MsgWeyardCampaignDockReply')<greet.index('KalayTolbiDocks_AshLandfallDecoy();')<greet.index('KalayTolbiDocks_OfferTraceInquiry();')<greet.index('MsgWeyardDockMissingArrival')
    assert greet.count('Event_Start();')==greet.count('Event_End();')==1
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text()); stock=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True)); ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    row=next(x for x in ledger['replacements'] if x['id']=='08404');assert stock['08404']==(row['context'],row['original']);assert now['08404']==(row['context'],row['revised'].replace('\n',r'\n'));validate('08404',stock['08404'][1],now['08404'][1])
    row=next(x for x in ledger['replacements'] if x['id']=='09832');assert stock['09832']==(row['context'],row['original']);assert now['09832']==(row['context'],row['revised'].replace('\n',r'\n'));validate('09832',stock['09832'][1],now['09832'][1])
    for i in [*range(12966,12970),13121]:
        key=str(i); row=next(x for x in ledger['additions'] if x['id']==key);assert now[key]==(row['context'],row['text'].replace('\n',r'\n'));validate(key,now[key][1],now[key][1])
