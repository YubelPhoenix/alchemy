"""Round212 live coda regression: the separately tested optional exchange is stubbed."""
import re
from test_pass295_continuity import ROOT, run_c
SC="games/tbs/src/scene/lalivero.c"
def parts(s):
    a=s.index('static void Lalivero_TalkToAshJenna(void) {'); b=s.index('\nconst struct SceneEntrance',a)
    return s[:a],s[a:b],s[b:]
def test_conditional_reunion_and_legacy():
    _,body,_=parts((ROOT/SC).read_text()); flags=sorted(set(re.findall(r'FLAG_\w+',body))); msgs=sorted(set(re.findall(r'Msg\w+',body))); actors=sorted(set(re.findall(r'ACTOR_\w+',body)))
    run_c('''#include <assert.h>
    enum {'''+','.join(flags)+''',FLAG_COUNT}; enum {'''+','.join(msgs)+''',MSG_COUNT}; enum {'''+','.join(actors)+''',FACING_EAST};
    enum {SPEAKER_WINDOW_BOTTOM_BAND=256};
    static int bits[FLAG_COUNT], seen[MSG_COUNT],msg;
    static int GameFlag_Get(int f){return bits[f];} static void GameFlag_Set(int f){bits[f]=1;}
    static void Event_Start(void){} static void Event_End(void){} static void Event_WaitFrames(int n){}
    static void Lalivero_SarahAshExchange(void){}
    static void Actor_FaceActor(int a,int b,int c){} static void Actor_FaceDirection(int a,int b,int c){}
    static void Event_SetMessageId(int m){msg=m;} static void Event_ShowMessageThenWait(int a,int b,int c){seen[msg]++;}
    static void AshWarp_Out(int a){} static void Actor_SetPosition(int a,int x,int z){}
    #define PIXELS(x) (x)
    '''+body+'''
    int main(void){ for(int mask=0;mask<8;mask++){
      for(int i=0;i<FLAG_COUNT;i++){bits[i]=0;}
      for(int i=0;i<MSG_COUNT;i++){seen[i]=0;}
      int dock=!!(mask&1),gate=!!(mask&2),lead=!!(mask&4);
      bits[FLAG_WEYARD_ASH_DOCKS_DECOY]=dock;bits[FLAG_DARK_ASH_GATE_FOUGHT]=gate;bits[FLAG_WEYARD_ASH_TOLBI_FALSE_LEAD]=lead;
      Lalivero_TalkToAshJenna();
      assert(seen[MsgWeyardAshCodaDockRecall]==dock && seen[MsgDarkLaliveroAshWatch]==!dock);
      assert(seen[MsgWeyardAshCodaGateRecall]==gate && seen[MsgWeyardAshCodaGateReply]==gate);
      assert(seen[MsgDarkLaliveroAshWaiting]==!gate && seen[MsgDarkLaliveroIsaacWiseOne]==!gate);
      assert(seen[MsgWeyardAshIsaacMedicine]==gate && seen[MsgWeyardAshLeadConsequenceIsaac]==lead);
      assert(seen[MsgDarkLaliveroAshBelief]==1 && seen[MsgDarkLaliveroIsaacPromise]==1 && bits[FLAG_DARK_ASH_JENNA_LALIVERO]);
    } return 0; }''')
