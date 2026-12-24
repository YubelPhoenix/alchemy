"""Exercise the exact reward code and the earned audience callback on host."""
import re, json, subprocess
from test_pass295_continuity import ROOT, section, run_c
from test_pass457_xian_aftercare import entries, validate

def test_vigil_reward_matrix():
    body=section('gaol.c','static void OssuaryVigilReward(void)','static void OssuaryVigilHint(void)')
    ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ITEM_\w+)',body)))
    run_c('#include <assert.h>\n#include <string.h>\nenum{'+','.join(ids)+',N};\n'+'''
static int f[N],full,calls,depth,msg,items;
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){assert(depth++==0);}static void Event_End(void){assert(depth--==1);}
static int PartyInventory_Add(int i){assert(i==ITEM_VIGIL_RING);calls++;if(full)return -1;items++;return 0;}
static void FieldMessage_Show(int m,int a){assert(a==1&&depth==1);msg=m;}
'''+body+'''
int main(void){for(int mask=0;mask<8;mask++)for(full=0;full<2;full++){
 memset(f,0,sizeof f);f[FLAG_OSSUARY_IMPRESSIONS_COMPARED]=mask&1;f[FLAG_OSSUARY_GUARDIAN_CLEARED]=(mask>>1)&1;f[FLAG_OSSUARY_VIGIL_CLAIMED]=(mask>>2)&1;calls=depth=msg=items=0;
 int eligible=(mask==3);OssuaryVigilReward();assert(calls==eligible&&!depth);assert(items==(eligible&&!full));assert(f[FLAG_OSSUARY_VIGIL_CLAIMED]==((mask>>2)||(eligible&&!full)));if(eligible)assert(msg==(full?MsgWeyardOssuaryVigilFull:MsgWeyardOssuaryVigilRing));
 OssuaryVigilReward();assert(calls==eligible*(1+full));assert(items==(eligible&&!full));
 if(eligible&&full){full=0;OssuaryVigilReward();assert(items==1&&f[FLAG_OSSUARY_VIGIL_CLAIMED]);full=1;}
 }return 0;}
''')

def test_earned_callback():
    body=section('babi_palace.c','    if (GameFlag_Get(FLAG_WEYARD_AJA_DOCKS_WITNESSED)) {','    Event_SetMessageId(MsgWeyardCampaignAjaIvan);')
    run_c('''#include <assert.h>
enum{FLAG_WEYARD_AJA_DOCKS_WITNESSED,FLAG_WEYARD_AJA_WAGE_STATEMENT,MsgWeyardCampaignAjaDockWitness,MsgWeyardAjaWageAudience,ACTOR_PARTY_LEADER};
static int flag,wage,count;
static int GameFlag_Get(int n){return n==FLAG_WEYARD_AJA_WAGE_STATEMENT?wage:flag;}
static void Event_SetMessageId(int m){assert(m==(wage?MsgWeyardAjaWageAudience:MsgWeyardCampaignAjaDockWitness));count++;}
static void Event_ShowMessageAndWait(int a,int f){assert(a==ACTOR_PARTY_LEADER&&!f);count++;}
static void callback(void){\n'''+body+'''}\nint main(void){callback();assert(count==0);flag=1;callback();assert(count==2);wage=1;callback();assert(count==4);return 0;}''')

def test_dialogue_and_equipment():
    p='games/tbs/text/en.po'; now=entries((ROOT/p).read_text()); old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True)); ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text())
    assert now['08086']!=old['08086']
    for i in ('12925','12926','12927'):
        assert i not in old and any(r['id']==i for r in ledger['additions']);validate(i,now[i][1],now[i][1])
    table=(ROOT/'games/tbs/src/game/item_table.c').read_text().split('// Vigil Ring:')[1].split('// Machete')[0]
    assert '.type = ITEM_TYPE_RING' in table and 'EQUIP_EFFECT_ADD_HP_REGEN, .amount = 6' in table and 'EQUIP_EFFECT_ADD_VENUS_RESIST, .amount = 15' in table
