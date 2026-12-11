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
static int f[40],shown[40],ready,available,mia,depth,msg;
static void *Actor_GetById(int a){return (a!=ACTOR_MIA||mia)?&ready:0;}
static int Xian_StageReliefMia(void){return !mia;}
static void Xian_UnstageReliefMia(int staged){assert(staged==!mia);}
static int Xian_ReliefAvailable(void){return available;}
static int Xian_ReliefCrateReady(void){return ready;}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(!v&&depth==1);if(a==ACTOR_MIA)assert(f[FLAG_IN_PARTY(MIA)]&&msg==MsgWeyardXianMiaNameClaim);shown[msg]++;}
'''+body+'''
int main(void){for(int mask=0;mask<16;mask++){memset(f,0,sizeof f);memset(shown,0,sizeof shown);depth=0;ready=!!(mask&1);available=!!(mask&2);mia=!!(mask&4);f[FLAG_IN_PARTY(MIA)]=!!(mask&8);Xian_TalkToReliefKegare();int done=ready&&available;int claim=done&&(mask&8);assert(f[FLAG_WEYARD_KEGARE_XIAN_RELIEF]==done);assert(shown[MsgWeyardXianMiaNameClaim]==!!claim&&shown[MsgWeyardXianKegareNameClaim]==!!claim);assert(!depth);if(done){Xian_TalkToReliefKegare();assert(shown[MsgWeyardKegareXianRepeat]==1&&shown[MsgWeyardXianMiaNameClaim]==!!claim&&!depth);}}return 0;}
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
