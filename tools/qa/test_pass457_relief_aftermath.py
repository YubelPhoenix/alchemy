"""Relief aftermath is earned, not proof of Aja's culpability."""
from test_pass295_continuity import section, run_c, ROOT
from test_pass457_xian_aftercare import entries
import json, subprocess


def test_miner_response_exact_source():
    body=section('altin.c','static void Altin_TalkToRecoveredMiner(void) {','// Optional material restitution.')
    run_c(r'''#include <assert.h>
enum {FLAG_WEYARD_ALTIN_SUPPLY_CLEARED,ACTOR_WEYARD_KEGARE_ALTIN,ACTOR_MAN_WATERS_SUBSIDED,MsgAltinTheVillageWentRightBackTo,MsgWeyardAltinMinerReliefRoute};
static int victory, optional, message, count, seen[2], starts, ends, rewards, kegare;
static int Altin_ShouldMeetKegare(void){return optional;}
static int Actor_GetById(int actor){return actor;}
static void Altin_KegareSupplies(void){kegare++;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static int GameFlag_Get(int f){assert(f==FLAG_WEYARD_ALTIN_SUPPLY_CLEARED);return victory;}
static void Event_SetMessageId(int m){message=m;}
static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_MAN_WATERS_SUBSIDED&&!v);seen[count++]=message;}
static void Altin_RemnantsSupplies(void){rewards++;}
'''+body+r'''
int main(void){for(int i=0;i<4;i++){victory=i&1;optional=i>>1;count=starts=ends=rewards=kegare=0;Altin_TalkToRecoveredMiner();if(optional){assert(kegare==1&&!count&&!starts&&!ends&&!rewards);}else{assert(count==1+victory&&starts==1&&ends==1&&rewards==1&&seen[0]==MsgAltinTheVillageWentRightBackTo);if(victory)assert(seen[1]==MsgWeyardAltinMinerReliefRoute);}}return 0;}
''')


def test_registered_new_dialogue_and_knowledge_limits():
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text()); parent=entries(subprocess.check_output(['git','show','feab2dbd06:'+p],cwd=ROOT,text=True)); baseline=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True))
    ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text()); add={x['id'] for x in ledger['additions']}
    for i in ('12916','12917','12918'):
        assert i in now and i in add and i not in parent
    assert parent['06739']==baseline['06739'] and now['06739']!=parent['06739']
    for i in range(12895,12900):
        k=str(i); assert now[k]!=parent[k] and 'Aja' not in now[k][1]
    assert 'this docket alone' in now['12899'][1]
    assert 'can send' in now['12918'][1]
