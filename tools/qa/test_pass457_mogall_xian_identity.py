"""Exercise actual Xian crate completion with and without a staged Mia actor."""
import re, json, subprocess
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries, validate

def test_xian_identity_claim_and_no_duplicate():
    body=section('xian.c','static void Xian_TalkToReliefKegare(void) {','// The witness chooses how the aid is recorded')
    ids=sorted(set(re.findall(r'(?:FLAG_WEYARD_\w+|Msg\w+)',body)))
    run_c('''#include <assert.h>
#include <string.h>
#define MIA 3
typedef int s32;
#define FLAG_IN_PARTY(x) (30+(x))
enum{ACTOR_WEYARD_KEGARE,ACTOR_WEYARD_RELIEF_CRATES,ACTOR_MIA,ACTOR_PARTY_LEADER};
'''+ 'enum{'+','.join(ids)+'};\n'+'''
#define PIXELS(v) (v)
#define SPEAKER_WINDOW_BOTTOM_BAND 0xc000
#define SPEAKER_PORTRAIT_RIGHT 0x2000
#define SPEAKER_PORTRAIT_LEFT 0x1000
#define ANIM_SHAKE_HEAD 5
static int f[40],shown[40],ready,available,mia,depth,msg,cam,follow,turn,shake,waits,arrive;
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int speed){assert(depth==1&&!mia&&x==288&&y==-1&&z==448&&speed==1);cam++;}
static void FieldCamera_WaitForArrival(void){assert(cam==1&&!follow);arrive++;}
static void FieldCamera_FollowActor(int a,int speed){assert(a==ACTOR_PARTY_LEADER&&speed==1&&depth==1&&cam==1);follow++;}
static void Actor_FaceActor(int a,int b,int frames){assert(depth==1&&!mia&&cam==1&&arrive==1&&!follow&&a!=b&&(frames==8||frames==12));turn++;}
static void Actor_SetAnimationAndWait(int a,int anim){assert(depth==1&&!mia&&a==ACTOR_MIA&&anim==ANIM_SHAKE_HEAD&&turn==2);shake++;}
static void Event_WaitFrames(int frames){assert(depth==1&&!mia&&cam==1&&(frames==16||frames==20));waits++;}
static void *Actor_GetById(int a){return (a!=ACTOR_MIA||mia)?&ready:0;}
static int Xian_StageReliefMia(void){return !mia;}
static void Xian_UnstageReliefMia(int staged){assert(staged==!mia);assert(follow==staged);}
static int Xian_ReliefAvailable(void){return available;}
static int Xian_ReliefCrateReady(void){return ready;}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v&&depth==1);if(msg==MsgWeyardXianMiaNameClaim){assert(f[FLAG_IN_PARTY(MIA)]&&(a&0xfff)==ACTOR_MIA);assert((a&0xf000)==(mia?0:0xe000));assert(shake==!mia);}
if(msg==MsgWeyardXianKegareNameClaim){assert((a&0xfff)==ACTOR_WEYARD_KEGARE);assert((a&0xf000)==(mia?0:0xd000));assert(waits==!mia);}
shown[msg]++;}
'''+body+'''
int main(void){for(int mask=0;mask<16;mask++){memset(f,0,sizeof f);memset(shown,0,sizeof shown);depth=cam=follow=turn=shake=waits=arrive=0;ready=!!(mask&1);available=!!(mask&2);mia=!!(mask&4);f[FLAG_IN_PARTY(MIA)]=!!(mask&8);Xian_TalkToReliefKegare();int done=ready&&available;int claim=done&&(mask&8);assert(f[FLAG_WEYARD_KEGARE_XIAN_RELIEF]==done);assert(shown[MsgWeyardXianMiaNameClaim]==!!claim&&shown[MsgWeyardXianKegareNameClaim]==!!claim);int directed=!!claim&&!mia;assert(cam==directed&&arrive==directed&&follow==directed&&shake==directed&&turn==4*directed&&waits==2*directed);assert(!depth);if(done){Xian_TalkToReliefKegare();assert(shown[MsgWeyardKegareXianRepeat]==1&&shown[MsgWeyardXianMiaNameClaim]==!!claim&&!depth&&cam==directed&&follow==directed);}}return 0;}
''')

def test_freight_testimony_only_on_completed_escort():
    body=section('mogall_forest.c','static void MogallForest_EscortTraveler(void) {','static void MogallForest_CheckEscort(void) {')
    assert body.index('if (!GameFlag_Get(FLAG_WEYARD_MOGALL_ESCORT_PENDING)) return;')<body.index('MsgWeyardMogallFreightPriority')
    assert body.index('MsgWeyardMogallEscortRecord')<body.index('} else {')<body.index('MsgWeyardMogallFreightPriority')<body.index('GameFlag_Set(FLAG_WEYARD_MOGALL_ESCORT_DONE)')
    assert body.count('MsgWeyardMogallFreightPriority')==1
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());row=next(r for r in ledger['replacements'] if r['id']=='06756');assert old['06756']==(row['context'],row['original']);assert new['06756']==(row['context'],row['revised'].replace('\n',r'\n'));validate('06756',old['06756'][1],new['06756'][1]);
    for id in ('12906','12907','12908'):
        assert id not in old and id in {a['id'] for a in ledger['additions']};validate(id,new[id][1],new[id][1])

def test_stage_template_expires_after_completion():
    s=(ROOT/'games/tbs/src/scene/xian.c').read_text()
    stage=s.split('static struct ActorTemplate sXianReliefMiaTemplates[] = {',1)[1].split('static void Xian_TalkToReliefKegare',1)[0]
    assert '{ ACTOR_MIA, FLAG_WEYARD_KEGARE_XIAN_RELIEF,' in stage
    assert 'Event_CallWithLastActiveActorId(sXianReliefMiaTemplates)' in stage
    assert 'Actor_ReleaseById(ACTOR_MIA)' in stage
    body=section('xian.c','static void Xian_TalkToReliefKegare(void) {','// The witness chooses how the aid is recorded')
    assert body.index('if (GameFlag_Get(FLAG_IN_PARTY(MIA)))') < body.index('Xian_StageReliefMia()')
    assert body.index('Xian_UnstageReliefMia(staged)') < body.index('GameFlag_Set(FLAG_WEYARD_KEGARE_XIAN_RELIEF)')
