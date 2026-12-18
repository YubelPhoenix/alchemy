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
    static int bits[FLAG_COUNT], seen[MSG_COUNT],msg,last,previous,started,ended,warped;
    static int GameFlag_Get(int f){return bits[f];} static void GameFlag_Set(int f){bits[f]=1;}
    static void Event_Start(void){started++;} static void Event_End(void){ended++;} static void Event_WaitFrames(int n){}
    static void Lalivero_SarahAshExchange(void){}
    static void Actor_FaceActor(int a,int b,int c){} static void Actor_FaceDirection(int a,int b,int c){}
    static void Event_SetMessageId(int m){msg=m;} static void Event_ShowMessageThenWait(int a,int b,int c){if(msg==MsgDarkLaliveroIsaacEvidence)assert(last==MsgDarkLaliveroAshBelief && a==ACTOR_PARTY_LEADER);
      if(msg==MsgDarkLaliveroAshBurden)assert(last==MsgDarkLaliveroIsaacEvidence && a==(ACTOR_LALIVERO_ASH_JENNA|SPEAKER_WINDOW_BOTTOM_BAND));
      if(msg==MsgDarkLaliveroIsaacInnocents)assert(last==MsgDarkLaliveroAshBurden && a==ACTOR_PARTY_LEADER);
      if(msg==MsgDarkLaliveroIsaacProof)assert(last==MsgDarkLaliveroAshOwnPath);
      if(msg==MsgJezeraAshRecall)assert(last==MsgDarkLaliveroIsaacProof);
      if(msg==MsgDarkLaliveroIsaacPromise)assert(last==(bits[FLAG_JEZERA_ASH_TOLBI_MET]?MsgJezeraAshRecall:MsgDarkLaliveroAshOwnPath));
      seen[msg]++;previous=last;last=msg;}
    static void AshWarp_Out(int a){warped++;} static void Actor_SetPosition(int a,int x,int z){}
    #define PIXELS(x) (x)
    '''+body+'''
    int main(void){ for(int mask=0;mask<1024;mask++){
      for(int i=0;i<FLAG_COUNT;i++){bits[i]=0;}
      for(int i=0;i<MSG_COUNT;i++){seen[i]=0;}
      started=ended=warped=0;last=previous=-1;
      int dock=!!(mask&1),gate=!!(mask&2),lead=!!(mask&4);
      bits[FLAG_WEYARD_ASH_DOCKS_DECOY]=dock;bits[FLAG_DARK_ASH_GATE_FOUGHT]=gate;bits[FLAG_WEYARD_ASH_TOLBI_FALSE_LEAD]=lead;
      bits[FLAG_JEZERA_ASH_TOLBI_MET]=!!(mask&8);
      bits[FLAG_WEYARD_ASH_CACHE_FOUND]=!!(mask&16);
      bits[FLAG_WEYARD_ASH_WARNING_DELIVERED]=!!(mask&32);
      bits[FLAG_WEYARD_GATE_HERB_GIVEN]=!!(mask&64);
      bits[FLAG_WEYARD_GATE_DRESSINGS_DELIVERED]=!!(mask&128);
      bits[FLAG_WEYARD_GATE_COURIER_DRESSINGS]=!!(mask&256);
      bits[FLAG_WEYARD_GATE_PLY_AID]=!!(mask&512);
      Lalivero_TalkToAshJenna();
      assert(seen[MsgDarkLaliveroIsaacEvidence]==1 && seen[MsgDarkLaliveroIsaacInnocents]==1);
      assert(seen[MsgDarkLaliveroIsaacProof]==!!(mask&8));
      assert(seen[MsgJezeraAshRecall]==!!(mask&8));
      assert(seen[MsgWeyardAshLetterRecall]==!!(mask&16));
      assert(seen[MsgWeyardAshWarningLaliveroIsaac]==!!(mask&32));
      assert(seen[MsgWeyardAshReliefIsaac]==!!(mask&64));
      assert(seen[MsgWeyardAshCourierClothIsaac]==(!!(mask&128)&&!!(mask&256)));
      assert(seen[MsgWeyardAshVillageClothIsaac]==(!!(mask&128)&&!(mask&256)));
      assert(seen[MsgWeyardAshGatePlyIsaac]==!!(mask&512));
      assert(seen[MsgDarkLaliveroAshBurden]==1 && seen[MsgDarkLaliveroAshFarewell]==1);
      assert(previous==MsgDarkLaliveroIsaacPromise && last==MsgDarkLaliveroAshFarewell);
      assert(started==1 && ended==1 && warped==1);
      assert(seen[MsgWeyardAshCodaDockRecall]==dock && seen[MsgDarkLaliveroAshWatch]==!dock);
      assert(seen[MsgWeyardAshCodaGateRecall]==gate && seen[MsgWeyardAshCodaGateReply]==gate);
      assert(seen[MsgDarkLaliveroAshWaiting]==!gate && seen[MsgDarkLaliveroIsaacWiseOne]==!gate);
      assert(seen[MsgWeyardAshIsaacMedicine]==gate && seen[MsgWeyardAshLeadConsequenceIsaac]==lead);
      assert(seen[MsgDarkLaliveroAshBelief]==1 && seen[MsgDarkLaliveroIsaacPromise]==1 && bits[FLAG_DARK_ASH_JENNA_LALIVERO]);
    } return 0; }''')
