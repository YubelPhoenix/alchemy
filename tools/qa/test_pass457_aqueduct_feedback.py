"""Exercise the actual state-dependent guidance functions with host flag stubs."""
from test_pass295_continuity import section, run_c


def test_notice_and_gauge_state_feedback():
    notice = section('gaol.c', 'static void AqueductNotice(void) {', 'static void AqueductWest(void) {')
    gauge = section('gaol.c', 'static void AqueductGauge(void) {', 'static void AqueductDrain(void) {')
    run_c('''#include <assert.h>
enum {FLAG_AQUEDUCT_WEST,FLAG_AQUEDUCT_OUTLET,FLAG_AQUEDUCT_EAST,FLAG_AQUEDUCT_INSPECTED,FLAG_AQUEDUCT_DRAINED,FLAG_AQUEDUCT_GAUGE};
enum {MsgWeyardAqueductNeedWest,MsgWeyardAqueductNeedOutlet,MsgWeyardAqueductNeedEast,MsgWeyardAqueductNeedInspection,MsgWeyardAqueductInspect,MsgWeyardAqueductRestoredNotice,MsgWeyardAqueductPressureSafe,MsgWeyardAqueductGauge};
static int flags[6],active,n,msg;
static void Event_Start(void){assert(!active);active=1;n=0;}
static void Event_End(void){assert(active&&n==1);active=0;}
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void FieldMessage_Show(int m,int v){assert(active&&v==1);msg=m;n++;}
'''+notice+gauge+'''
int main(void){
 for(int i=0;i<6;i++){AqueductNotice();assert(msg==i&&!active);if(i<5)flags[i]=1;}
 AqueductGauge();assert(flags[FLAG_AQUEDUCT_GAUGE]&&msg==MsgWeyardAqueductPressureSafe&&!active);
 flags[FLAG_AQUEDUCT_DRAINED]=0;AqueductGauge();assert(msg==MsgWeyardAqueductGauge&&!active);
 return 0;
}''')
