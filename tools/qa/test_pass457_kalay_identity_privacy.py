"""Run actual Kalay identity scene and privacy predicate across earned flags.
No native actor placement or natural playthrough approval is implied."""
import re, json, subprocess
from test_pass295_continuity import ROOT, run_c, section
from test_pass457_xian_aftercare import entries, validate


def test_witness_and_restitution_membership():
    body=section('kalay.c','static void Kalay_MiaReputationFollowup(void) {','// The worker\'s warning is separate')
    msgs=sorted(set(re.findall(r'Msg\w+',body)))
    run_c('''#include <assert.h>
enum {FLAG_WEYARD_ALTIN_SHOP_CLEARED,FLAG_WEYARD_ALTIN_MEDICINE_REPLACED,FLAG_WEYARD_KEGARE_ALTIN_WITNESSED,FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES,FLAG_WEYARD_MIA_DOUBLE_WITNESSED,MIA};
#define FLAG_IN_PARTY(x) (x)
enum {ACTOR_MIA, ACTOR_WOMAN_ON_LAMAKAN_DESERT};
'''+ 'enum{'+','.join(msgs)+'};\n'+'''
static int flags[6], msg, seen[32], depth;
static int GameFlag_Get(int v){return flags[v];}
static void GameFlag_Set(int v){assert(v==FLAG_WEYARD_MIA_DOUBLE_WITNESSED&&flags[MIA]);flags[v]=1;}
static void Event_Start(void){assert(depth++==0);}
static void Event_End(void){assert(--depth==0);}
static void Event_SetMessageId(int v){msg=v;}
static void Event_ShowMessageAndWait(int a,int v){assert(depth==1&&!v);assert(a!=ACTOR_MIA||flags[MIA]);seen[msg]++;}
'''+body+'''
static void reset(int mask){for(int i=0;i<6;i++)flags[i]=(mask>>i)&1;for(int i=0;i<32;i++)seen[i]=0;}
int main(void){for(int mask=0;mask<64;mask++){
reset(mask);int active=flags[MIA],old=flags[FLAG_WEYARD_MIA_DOUBLE_WITNESSED],reputation=active&&flags[FLAG_WEYARD_ALTIN_SHOP_CLEARED];
Kalay_WitnessMiaDouble();assert(depth==0&&seen[MsgKalayLamakanTrouble]==1);
assert(seen[MsgWeyardKegareKalayMia]==active&&seen[MsgWeyardKalayMiaProtect]==active&&seen[MsgWeyardKalayWitnessPromise]==active);
assert(seen[MsgWeyardKalayMiaAltinRecall]==(active&&flags[FLAG_WEYARD_KEGARE_ALTIN_WITNESSED]));
assert(seen[MsgWeyardKalayMiaMedicine]==(active&&flags[FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES]));
assert(seen[MsgWeyardKalayMiaShopCleared]==reputation&&seen[MsgWeyardKalayMiaRestitution]==(reputation&&flags[FLAG_WEYARD_ALTIN_MEDICINE_REPLACED]));
assert(flags[FLAG_WEYARD_MIA_DOUBLE_WITNESSED]==(old||active));
reset(mask);Kalay_RepeatMiaDouble();assert(depth==0&&seen[MsgWeyardKegareKalayRepeat]==1);
assert(seen[MsgWeyardKalayMiaShopCleared]==reputation&&seen[MsgWeyardKalayMiaRestitution]==(reputation&&flags[FLAG_WEYARD_ALTIN_MEDICINE_REPLACED]));assert(flags[FLAG_WEYARD_MIA_DOUBLE_WITNESSED]==old);
}return 0;}
''')


def test_catalogue_provenance():
    path='games/tbs/text/en.po'; now=entries((ROOT/path).read_text()); parent=entries(subprocess.check_output(['git','show','067820adc4:'+path],cwd=ROOT,text=True)); base=entries(subprocess.check_output(['git','show','09c1b067e4:'+path],cwd=ROOT,text=True)); ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());
    for r in ledger['replacements'][-1:]+ledger['original_ashfall_revisions'][-3:]:
        i=r['id'];assert parent[i]==(r['context'],r['original']);assert now[i]==(r['context'],r['revised'].replace('\n',r'\n'));validate(i,parent[i][1],now[i][1]);assert now[i]!=parent[i]
    assert base['10657']==parent['10657']
