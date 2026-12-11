"""Exercise the actual optional rematch selection across earlier victories."""
from test_pass295_continuity import section, run_c


def test_earned_rematches_preserve_unearned_and_repeat_routes():
    kalay = section('kalay.c', '  if (!returning) {\n    Event_SetMessageId(MsgDarkSarahIsaac);', '  // The merchant\'s missing-person list')
    tolbi = section('tolbi.c', '  SARAH_ISAAC_SAYS(MsgDarkSarahTolbiIsaac);', '  Event_SetMessageId(MsgWeyardSarahListSparChoice);')
    run_c('''#include <assert.h>
enum {FLAG_DARK_SARAH_VAULT_FOUGHT, FLAG_DARK_SARAH_FOUGHT};
enum {MsgDarkSarahIsaac, MsgSarahKalayRematch, MsgDarkSarahChallenge, MsgDarkSarahTolbiIsaac, MsgDarkSarahTolbiChallenge, MsgSarahTolbiRematch};
enum {ACTOR_PARTY_LEADER, ACTOR_TOLBI_SARAH, SARAH_SCENE_SPEAKER_FLAGS=0xE000};
static int f[2], seen[6], msg;
static int GameFlag_Get(int id){return f[id];}
static void Event_SetMessageId(int m){msg=m;}
static void Event_ShowMessageThenWait(int a,int b,int c){(void)a;(void)b;(void)c;seen[msg]++;}
static void Kalay_SarahSays(void){seen[msg]++;}
#define SARAH_ISAAC_SAYS(m) (seen[m]++)
#define SARAH_SAYS(a,m) (seen[m]++)
static void kalay(int returning){'''+kalay+'''}
static void tolbi(void){'''+tolbi+'''}
int main(void){for(int v=0;v<2;v++)for(int k=0;k<2;k++)for(int r=0;r<2;r++){
 for(int i=0;i<6;i++){seen[i]=0;}f[0]=v;f[1]=k;kalay(r);tolbi();
 assert(seen[MsgDarkSarahIsaac]==!r);
 assert(seen[MsgSarahKalayRematch]==(!r&&v));
 assert(seen[MsgDarkSarahChallenge]==(!r&&!v));
 assert(seen[MsgDarkSarahTolbiIsaac]==1&&seen[MsgDarkSarahTolbiChallenge]==1);
 assert(seen[MsgSarahTolbiRematch]==(v||k));
 assert(f[0]==v&&f[1]==k);
}return 0;}
''')
