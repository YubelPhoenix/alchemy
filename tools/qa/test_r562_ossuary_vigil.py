"""Exact source: two reveals OR legacy comparison, guardian clear, reward once."""
import re
from test_pass295_continuity import section, run_c


def test_ring_truth_table_and_full_bag_retry():
    source = section('ossuary.inc', 'static s32 OssuaryVigilMarksReady(void)', 'static void OssuarySealedGrave(void)')
    names = sorted(set(re.findall(r'(?:FLAG_\w+|MsgWeyardOssuary\w+)', source)))
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;
enum { ITEM_VIGIL_RING=14 };\n''' + 'enum {' + ','.join(names) + ',N};\n' + '''
static int f[N], depth, full, count, attempts, last;
static int GameFlag_Get(int a){return f[a];}
static void GameFlag_Set(int a){f[a]=1;}
static void Event_Start(void){assert(!depth++);}
static void Event_End(void){assert(depth--==1);}
static void FieldMessage_Show(int m,int a){assert(a==1);last=m;}
static int PartyInventory_Add(int i){assert(i==ITEM_VIGIL_RING);attempts++;if(full)return -1;count++;return 0;}
static void OssuaryRegister(void){}
''' + source + '''
int main(void){
 for(int west=0;west<2;west++)for(int east=0;east<2;east++)
 for(int old=0;old<2;old++)for(int won=0;won<2;won++)for(int claimed=0;claimed<2;claimed++){
  memset(f,0,sizeof(f));count=attempts=depth=full=last=0;
  f[FLAG_OSSUARY_WEST_IMPRESSION]=west;f[FLAG_OSSUARY_EAST_IMPRESSION]=east;
  f[FLAG_OSSUARY_IMPRESSIONS_COMPARED]=old;f[FLAG_OSSUARY_GUARDIAN_CLEARED]=won;f[FLAG_OSSUARY_VIGIL_CLAIMED]=claimed;
  int eligible=won&&(old||(west&&east))&&!claimed;
  OssuaryVigilHint();assert((last==MsgWeyardOssuaryCryptHint)==eligible);
  full=1;OssuaryNamelessCrypt();assert(attempts==eligible&&!count&&f[FLAG_OSSUARY_VIGIL_CLAIMED]==claimed);
  full=0;OssuaryNamelessCrypt();OssuaryNamelessCrypt();
  assert(count==eligible&&attempts==eligible*2&&!depth);
  assert(f[FLAG_OSSUARY_VIGIL_CLAIMED]==(claimed||eligible));
 }
 memset(f,0,sizeof(f)); f[FLAG_OSSUARY_WEST_IMPRESSION]=f[FLAG_OSSUARY_EAST_IMPRESSION]=1;
 f[FLAG_OSSUARY_WEST_READ]=f[FLAG_OSSUARY_EAST_READ]=1;
 OssuaryRegisterWithImpressions();assert(f[FLAG_OSSUARY_IMPRESSIONS_COMPARED]);
 return 0;
}
''')
