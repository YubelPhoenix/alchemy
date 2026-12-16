"""The independent mine reward must remain accessible without Kegare."""
import re, json, subprocess
from test_pass295_continuity import ROOT, section, run_c
from test_pass457_xian_aftercare import entries, validate

def test_exact_trigger_priority_and_all_flags():
    s=(ROOT/'games/tbs/src/scene/altin.c').read_text()
    rows=[l.strip() for l in s.splitlines() if '{TRIGGER_TALK, ACTOR_MAN_WATERS_SUBSIDED,' in l]
    assert len(rows)==5
    run_c('''#include <assert.h>
enum {TRIGGER_TALK,ACTOR_MAN_WATERS_SUBSIDED,FLAG_HYDROS_STATUES_DEFEATED=1,FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES=2,FLAG_WEYARD_KEGARE_EARLY=3,FLAG_WEYARD_ALTIN_REMNANTS_CLEARED=4,MsgAltinTheWatersAroundHereHaveSubsided=10,Altin_ReplaceMedicine,Altin_TalkToRecoveredMiner,MsgAltinTheVillageWentRightBackTo};
#define IF_FLAG_SET(f) (128+(f))
#define CONDITION_ALWAYS 0
#define EVENT(x) x
#define MSGNO(x) x
struct Trigger {int type,actor,condition,result;};
static struct Trigger rows[]={
'''+ '\n'.join(rows)+'''};
int main(void){for(int mask=0;mask<16;mask++){int got=-1;for(int i=0;i<5;i++){int c=rows[i].condition;int match=!c||(c>=128?!!(mask&(1<<(c-129))):!(mask&(1<<(c-1))));if(match){got=rows[i].result;break;}}
int expected=!(mask&1)?MsgAltinTheWatersAroundHereHaveSubsided:(mask&2)?Altin_ReplaceMedicine:(mask&12)?Altin_TalkToRecoveredMiner:MsgAltinTheVillageWentRightBackTo;assert(got==expected);}return 0;}
''')

def test_reward_transaction_and_independent_miner_route():
    body=section('altin.c','static void Altin_RemnantsSupplies(void) {','// Optional material restitution.')
    run_c('''#include <assert.h>
enum{FLAG_WEYARD_ALTIN_REMNANTS_CLEARED,FLAG_WEYARD_ALTIN_ROUTE_SUPPLIES,FLAG_WEYARD_ALTIN_SUPPLY_CLEARED,MsgWeyardAltinMinerReliefRoute,MsgWeyardAltinRouteSupplies,MsgWeyardAltinRouteFull,MsgWeyardAltinRouteGiven,MsgAltinTheVillageWentRightBackTo,ACTOR_MAN_WATERS_SUBSIDED,ACTOR_WEYARD_KEGARE_ALTIN,ITEM_SMOKE_BOMB};
static int f[3],full,attempts,granted,depth,meet,incident;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){assert(x==1);f[x]=1;}
static void Event_SetMessageId(int m){}static void Event_ShowMessageAndWait(int a,int v){assert(a==ACTOR_MAN_WATERS_SUBSIDED&&depth==1);}
static int PartyInventory_GiveItem(int i,int unused){assert(i==ITEM_SMOKE_BOMB&&!unused);attempts++;if(full)return -1;granted++;return 0;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int Altin_ShouldMeetKegare(void){return meet;}static int Actor_GetById(int i){return 1;}static void Altin_KegareSupplies(void){incident++;}
'''+body+'''
int main(void){for(int m=0;m<2;m++){f[0]=m;f[1]=0;full=1;attempts=granted=depth=meet=incident=0;Altin_TalkToRecoveredMiner();assert(attempts==m&&!granted&&!f[1]);full=0;Altin_TalkToRecoveredMiner();Altin_TalkToRecoveredMiner();assert(attempts==2*m&&granted==m&&f[1]==m&&!depth&&!incident);}meet=1;Altin_TalkToRecoveredMiner();assert(incident==1&&granted==1&&!depth);return 0;}
''')

def test_registered_vanilla_revisions():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
    for i in ('09973','10380'):
        row=rows[i];assert old[i]==(row['context'],row['original']);assert new[i]==(row['context'],row['revised'].replace('\n',r'\n'));validate(i,old[i][1],new[i][1]);assert old[i]!=new[i]
