"""Exercise the actual optional Tolbi witness helper, including every flag combination."""
from test_pass295_continuity import ROOT, run_c
from test_pass457_xian_aftercare import entries


def test_witness_requires_earned_warning_and_mia():
    s=(ROOT/'games/tbs/src/scene/kalay_tolbi_docks.c').read_text()
    body=s.split('static void KalayTolbiDocks_KegareWarningWitness(void) {',1)[1].split('struct Trigger gKalayTolbiDocks_TolbiTriggers',1)[0]
    run_c('''#include <assert.h>
enum {FLAG_WEYARD_MIA_DOUBLE_WITNESSED, FLAG_WEYARD_KEGARE_WARNING_DELIVERED,MIA,FLAG_DARK_KEGARE_WON,FLAG_COLOSSO_OVER};
#define FLAG_IN_PARTY(x) (x)
enum {MsgKalayTolbiDocksIfYoureGoingToTolbiKeep,MsgWeyardKegareTolbiWarning};
enum {ACTOR_WOMAN_POINTING_WEST};
static int mask, m, started, ended, count, seen[2];
static int GameFlag_Get(int f){return (mask>>f)&1;}
static void Event_Start(void){started++;}
static void Event_End(void){ended++;}
static void Event_SetMessageId(int id){m=id;}
static void Event_ShowMessageAndWait(int a,int b){assert(a==ACTOR_WOMAN_POINTING_WEST);assert(started==1&&!ended);if(!count)assert(m==0);count++;seen[m]++;}
static void KalayTolbiDocks_KegareWarningWitness(void){'''+body+'''
int main(void){for(mask=0;mask<32;mask++){
 started=ended=count=seen[0]=seen[1]=0;
 KalayTolbiDocks_KegareWarningWitness();
 assert(started==1&&ended==1&&seen[0]==1);
 assert(seen[1]==(mask==7));assert(count==1+(mask==7));
 }return 0;}
''')
    triggers=s.split('struct Trigger gKalayTolbiDocks_TolbiTriggers[] = {',1)[1].split('};',1)[0]
    assert triggers.count('TRIGGER_TALK, ACTOR_WOMAN_POINTING_WEST, CONDITION_ALWAYS, EVENT(KalayTolbiDocks_KegareWarningWitness)')==1
    assert 'ACTOR_WOMAN_POINTING_WEST, CONDITION_ALWAYS, MSGNO(MsgKalayTolbiDocksIGetTheFeelingThatIt)' in triggers
    assert 'GameFlag_Set' not in body


def test_dialogue_keeps_private_identity_and_layout():
    cat=entries((ROOT/'games/tbs/text/en.po').read_text())
    assert cat['13155'][0]=='MsgWeyardKegareTolbiWarning'
    assert 'I told her nothing.' in cat['13155'][1]
    assert 'Kegare' not in cat['13155'][1]
    assert 'I warned the families.' in cat['13032'][1]
    for id in ('13024','13032','13033','13155'):
        for page in cat[id][1].removesuffix('{end_wait}').split('{page_break}'):
            assert len(page.split(r'\n'))<=3
            assert all(0<len(line)<=27 for line in page.split(r'\n'))
