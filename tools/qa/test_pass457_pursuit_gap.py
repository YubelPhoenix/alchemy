"""Exercise the actual earned choice and independent one-time reserve branch."""
import re
from test_pass295_continuity import section, run_c, ROOT


def test_earned_reserve_order_and_full_bag_retry():
    s=(ROOT/'games/tbs/src/scene/babi_palace.c').read_text()
    choice=re.search(r'    if \(GameFlag_Get\(FLAG_WEYARD_AJA_CARGO_ACCOUNT_FILED\)\) \{.*?\n    }',s,re.S).group(0)
    relief=section('suhalla_gate.c','static void SuhallaGate_AjaReserveRelief(void) {','static void SuhallaGate_TalkToWestGuardAfterAttack(void)')
    ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ACTOR_\w+|ITEM_\w+)',choice+relief)))
    run_c('''#include <assert.h>
enum{'''+','.join(ids)+'''};
static int f[100],msg,answer,asks,full,items,attempts;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageAndWait(int a,int b){}
static void FieldMessage_ShowAtActor(int a,int b){assert((a==ACTOR_IODEM&&msg==MsgWeyardAjaReserveChoice)||(a==ACTOR_WEST_GUARD&&msg==MsgWeyardAjaReserveTakeChoice));}
static int Event_AskYesNoWithActorAnimation(int a,int b){asks++;return answer;}
static int PartyInventory_Add(int item){assert(item==ITEM_VIAL);attempts++;if(full)return -1;items++;return 0;}
static void choice(void){'''+choice+'''}\n'''+relief+'''
int main(void){
choice();SuhallaGate_AjaReserveRelief();assert(!asks&&!items&&!attempts);
f[FLAG_WEYARD_AJA_CARGO_ACCOUNT_FILED]=1;answer=1;choice();assert(asks==1&&!f[FLAG_WEYARD_AJA_INDEPENDENT_ORDERS]);SuhallaGate_AjaReserveRelief();assert(!attempts);
answer=0;choice();assert(asks==2&&f[FLAG_WEYARD_AJA_INDEPENDENT_ORDERS]);full=1;SuhallaGate_AjaReserveRelief();assert(attempts==1&&!items&&!f[FLAG_WEYARD_AJA_RELIEF_CLAIMED]&&msg==MsgWeyardAjaReserveFull);
full=0;SuhallaGate_AjaReserveRelief();assert(items==1&&f[FLAG_WEYARD_AJA_RELIEF_CLAIMED]&&msg==MsgWeyardAjaReserveVial);SuhallaGate_AjaReserveRelief();assert(attempts==2&&items==1);
assert(!f[FLAG_WEYARD_AJA_RELIEF_DONATED]);
// A deliberate donation neither consumes a party item nor grants a reward.
f[FLAG_WEYARD_AJA_RELIEF_CLAIMED]=0;answer=1;full=1;SuhallaGate_AjaReserveRelief();
assert(f[FLAG_WEYARD_AJA_RELIEF_DONATED]&&!f[FLAG_WEYARD_AJA_RELIEF_CLAIMED]);assert(items==1&&attempts==2&&msg==MsgWeyardAjaReserveDonated);
answer=0;full=0;SuhallaGate_AjaReserveRelief();assert(items==1&&attempts==2&&msg==MsgWeyardAjaReserveDonatedRepeat);
// Earlier saves with a claimed reserve never reopen a disposition choice.
f[FLAG_WEYARD_AJA_RELIEF_DONATED]=0;f[FLAG_WEYARD_AJA_RELIEF_CLAIMED]=1;int oldasks=asks;SuhallaGate_AjaReserveRelief();assert(asks==oldasks&&attempts==2);

return 0;}
''')


def test_pursuit_gap_recent_messages():
    s=(ROOT/'tools/dark_story/phase457_sheba_request.tsv').read_text()
    assert 'When I last saw Felix,' in s
    assert 'What if I sent you' in s
    assert 'While Babi held a girl' in s
    assert 'Felix is with Jenna.' not in s
    assert 'He would see his sister' not in s
