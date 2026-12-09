"""Preserve the warning's earned conditions, all prior clues and repeat handling."""
import re, json, subprocess
from test_pass295_continuity import ROOT, section, run_c
from test_pass457_xian_aftercare import entries, validate

def test_exact_relay_and_consequence_events():
    body=section('babi_lighthouse.c','static void BabiLighthouse_WorkerAshWarning(void) {','static void BabiLighthouse_WorkerPartner(void) {')
    msgs=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
enum {FLAG_WEYARD_ASH_WARNING_ACCEPTED,FLAG_WEYARD_ASH_WARNING_DELIVERED};
enum {ACTOR_WORKER_STRANGE_FOLK,ACTOR_WORKER_DAY_OFF,ACTOR_PARTY_LEADER,ACTOR_WORKER_ODD_PLACE,ACTOR_WORKER_CUTTING_STONES};
#define PIXELS(x) ((x)*65536)
static int f[2], present,depth,writes,walks,count,last,partner_said;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){assert(x==1&&partner_said);f[x]=1;writes++;}
static int Actor_GetById(int a){assert(a==ACTOR_WORKER_DAY_OFF);return present;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static void Event_SetMessageId(int m){last=m;}
'''+'enum{'+','.join(msgs)+'};\n'+'''
static void Event_ShowMessageAndWait(int a,int v){assert(depth==1&&!v);count++;if(last==MsgWeyardAshWarningPartner){assert(a==ACTOR_WORKER_DAY_OFF);partner_said++;}}
static void Actor_Stop(int a){assert(a==ACTOR_WORKER_DAY_OFF);}
static void Actor_SetSpeed(int a,int x,int z){assert(a==ACTOR_WORKER_DAY_OFF);}
static void Actor_WalkToAndWait(int a,int x,int z){assert(a==ACTOR_WORKER_DAY_OFF);walks++;}
static void Actor_FaceActor(int a,int b,int c){}
'''+body+'''
int main(void){for(int accepted=0;accepted<2;accepted++)for(int delivered=0;delivered<2;delivered++)for(present=0;present<2;present++){
 f[0]=accepted;f[1]=delivered;depth=writes=walks=count=partner_said=0;
 BabiLighthouse_WorkerAshWarning();int fresh=accepted&&!delivered&&present;assert(f[1]==(delivered||fresh));assert(writes==fresh&&walks==3*fresh&&partner_said==fresh);assert(!depth);
 BabiLighthouse_WorkerAshWarning();assert(writes==fresh&&walks==3*fresh&&!depth);}
 count=depth=0;BabiLighthouse_WorkerOddWarned();assert(count==2&&!depth&&last==MsgWeyardAshCrewRoadTalk);BabiLighthouse_WorkerStoneWarned();assert(count==4&&!depth&&last==MsgWeyardAshCrewStoneTalk);return 0;}
''')

def test_exact_condition_priority_and_single_writer():
    s=(ROOT/'games/tbs/src/scene/babi_lighthouse.c').read_text();t=s.split('struct Trigger gBabiLighthouse_RoadTriggers[] = {')[1]
    for actor in ('ACTOR_WORKER_ODD_PLACE','ACTOR_WORKER_CUTTING_STONES'):
        for trigger in ('TRIGGER_TALK','PSYNERGY_ON_ACTOR(ABILITY_MIND_READ)'):
            rows=re.findall(r'\{'+re.escape(trigger)+r', '+actor+r',\s*(.*?)\}',t,re.S);assert len(rows)==2
            assert rows[0].startswith('IF_FLAG_SET(FLAG_WEYARD_ASH_WARNING_DELIVERED)') and rows[1].startswith('CONDITION_ALWAYS')
    assert s.count('GameFlag_Set(FLAG_WEYARD_ASH_WARNING_DELIVERED)')==1

def test_preserved_thoughts_and_registered_vanilla():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
    restored={r['id']:r for r in ledger['restored_vanilla']}
    assert new['08092']==old['08092']==(restored['08092']['context'],restored['08092']['restored'])
    assert restored['08092']['revised'].replace('\n',r'\n')!=new['08092'][1]
    for i in ('08517',):
        r=rows[i];assert old[i]==(r['context'],r['original']);assert new[i]==(r['context'],r['revised']);validate(i,old[i][1],new[i][1])
    for prior,addition in [('09927','12796'),('09928','12797')]:
        assert new[addition][1].startswith(new[prior][1].removesuffix('{end_wait}')+'{page_break}')
