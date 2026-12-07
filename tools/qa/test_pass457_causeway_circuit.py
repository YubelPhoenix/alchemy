"""Causeway: compiled native callback contracts, not a substitute for mGBA."""
import re, json, subprocess, sys
from pathlib import Path
from test_pass295_continuity import run_c, section, ROOT
sys.path.insert(0,str(ROOT/'tools'))
from dark_story_rewrite import decode_msgstr, validate

def test_circuit_all_flag_orders_full_bag_and_repeat():
    body=section('umbral_rift.c','static void UmbralRift_ChargeCauseway(s32 step)', 'static struct Trigger sUmbralFountainTriggers[]')
    run_c('''#include <assert.h>
typedef int s32;
enum{UMBRAL_CAUSEWAY_WEST_STEP=34,UMBRAL_CAUSEWAY_EAST_STEP};
enum{FLAG_RIFT_CAUSEWAY_WEST,FLAG_RIFT_CAUSEWAY_EAST,FLAG_RIFT_CAUSEWAY_CLAIMED};
enum{ACTOR_CAUSEWAY_WEST,ACTOR_CAUSEWAY_EAST,ACTOR_RIFT_FEATURE};
enum{SPRITE_COLOR_WHITE=1,SPRITE_COLOR_NORMAL,SE_WARP,ITEM_PSY_CRYSTAL,MsgRiftCausewayCircuitHint,MsgRiftCausewayCircuitFull,MsgRiftCausewayCircuitDone};
static int f[3],full,items,restored,sounded,lastmsg,displayed,depth,respawned;
static void Actor_Respawn(void){respawned++;}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Actor_ConfigureSpriteColor(int a,int c){assert(a>=0&&a<3&&c>0);}
static void Sound_PlaySong(int x){assert(x==SE_WARP);sounded++;}
static void Event_Start(void){depth++;}static void Event_End(void){depth--;}
static void Event_WaitFrames(int x){assert(x==20);}
static void Party_RestoreHpPp(int x){assert(x==1);restored++;}
static int PartyInventory_Add(int x){assert(x==ITEM_PSY_CRYSTAL);if(full)return -1;items++;return 0;}
static void FieldMessage_Show(int m,int a){assert(a==1);lastmsg=m;}
static void ItemDisplay_ShowItem(int x,int a){assert(x==ITEM_PSY_CRYSTAL&&a==3);displayed++;}
'''+body+'''
int main(void){for(int order=0;order<2;order++){
f[0]=f[1]=f[2]=items=restored=sounded=displayed=depth=respawned=0;full=1;
UmbralRift_ChargeCauseway(99);assert(!f[0]&&!f[1]&&!sounded);
UmbralRift_Rest();assert(lastmsg==MsgRiftCausewayCircuitHint&&restored==1);
UmbralRift_ChargeCauseway(34+order);assert(f[order]&&!f[1-order]&&sounded==1);
UmbralRift_ChargeCauseway(34+order);assert(sounded==1&&respawned==1);
UmbralRift_Rest();assert(!items&&!f[2]&&lastmsg==MsgRiftCausewayCircuitHint);
UmbralRift_ChargeCauseway(35-order);assert(f[0]&&f[1]&&sounded==2&&respawned==2);
UmbralRift_Rest();assert(lastmsg==MsgRiftCausewayCircuitFull&&!f[2]&&!items);
full=0;UmbralRift_Rest();assert(f[2]&&items==1&&displayed==1&&lastmsg==MsgRiftCausewayCircuitDone);
UmbralRift_Rest();assert(items==1&&displayed==1&&restored==5&&depth==0);
}return 0;}
''')

def test_baseline_and_exact_replacements():
    p='games/tbs/text/en.po'
    def entries(s):return {m[2]:(m[1],decode_msgstr(b)) for b in re.split(r'\n\s*\n',s) if (m:=re.search(r'^msgctxt "([^"\n]+)"\nmsgid "([0-9]{5})"$',b,re.M))}
    a=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));b=entries((ROOT/p).read_text());m=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={x['id']:x for x in m['replacements']}
    for id in ('04629','04630','04722'):
        assert a[id]==(rows[id]['context'],rows[id]['original'])
        assert b[id]==(rows[id]['context'],rows[id]['revised'].replace('\n',r'\n'))
        assert a[id]!=b[id];validate(id,a[id][1],b[id][1])
    for id in ('12711','12712','12713'):
        assert id not in a;validate(id,b[id][1],b[id][1])
