"""Exercise the actual post-Venus grain order event bodies with a flag matrix."""
import re
from pathlib import Path
from test_pass295_continuity import run_c
ROOT=Path(__file__).resolve().parents[2]
def test_independent_evidence_and_no_premature_revocation():
    s=(ROOT/'games/tbs/src/scene/lalivero.c').read_text()
    body=s[s.index('static void Lalivero_OrderSay('):s.index('static void Lalivero_SarahAshExchange(')]
    flags=sorted(set(re.findall(r'FLAG_\w+',body)))
    msgs=sorted(set(re.findall(r'Msg\w+',body)))
    actors=sorted(set(re.findall(r'ACTOR_\w+',body)))
    run_c('''#include <assert.h>
typedef int s32;
enum {'''+','.join(flags)+''', FLAG_COUNT};
enum {'''+','.join(msgs)+'''};
enum {'''+','.join(actors)+''',FACING_NORTH};
static int bits[FLAG_COUNT],moves,message,choice;
static int GameFlag_Get(int f){return bits[f];}
static void GameFlag_Set(int f){bits[f]=1;}
static void Event_Start(void){}
static void Event_End(void){}
static void Event_SetMessageId(int id){message=id;}
static void Event_ShowMessageAndWait(int a,int f){}
static void FieldMessage_ShowAtActor(int a,int f){}
static int Event_AskYesNoWithActorAnimation(int a,int f){return choice;}
static void Actor_WalkToAndWait(int a,int x,int z){moves++;}
static void Actor_FaceDirection(int a,int b,int c){}
'''+body+'''
static void reset(void){for(int i=0;i<FLAG_COUNT;i++)bits[i]=0; moves=0;bits[FLAG_SUHALLA_GATE_ATTACK_SEEN]=1;}
int main(void){
for(int order=0;order<2;order++){
 reset();
 Lalivero_ResidentAfterVenus();Lalivero_EastSoldierAfterVenus();
 assert(!bits[FLAG_WEYARD_LALIVERO_ORDER_WITNESS]&&!bits[FLAG_WEYARD_LALIVERO_ORDER_COPY]);
 Lalivero_WestSoldierAfterVenus();assert(bits[FLAG_WEYARD_LALIVERO_ORDER_REQUEST]);
 if(order){Lalivero_ResidentAfterVenus();assert(bits[FLAG_WEYARD_LALIVERO_ORDER_WITNESS]&&!bits[FLAG_WEYARD_LALIVERO_ORDER_COPY]);}
 else {Lalivero_EastSoldierAfterVenus();assert(bits[FLAG_WEYARD_LALIVERO_ORDER_COPY]&&!bits[FLAG_WEYARD_LALIVERO_ORDER_WITNESS]);}
 Lalivero_WestSoldierAfterVenus();assert(!bits[FLAG_WEYARD_LALIVERO_ORDER_REVOKED]&&!moves);
 if(order)Lalivero_EastSoldierAfterVenus();else Lalivero_ResidentAfterVenus();
 Lalivero_WestSoldierAfterVenus();assert(bits[FLAG_WEYARD_LALIVERO_ORDER_REVOKED]&&moves==3);
 Lalivero_WestSoldierAfterVenus();Lalivero_ResidentAfterVenus();Lalivero_EastSoldierAfterVenus();assert(moves==3);
}
reset();bits[FLAG_SUHALLA_GATE_ATTACK_SEEN]=0;Lalivero_WestSoldierAfterVenus();assert(!bits[FLAG_WEYARD_LALIVERO_ORDER_REQUEST]);
// Exact-source early evidence qualification and both choices; no pre-Venus revocation.
for(int mask=0;mask<8;mask++)for(choice=0;choice<2;choice++){
 reset();bits[FLAG_SUHALLA_GATE_ATTACK_SEEN]=!!(mask&1);
 bits[FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN]=!!(mask&2);
 bits[FLAG_WEYARD_AJA_EXECUTION_WITNESSED]=!!(mask&4);
 Lalivero_ResidentBeforeVenus();
 int earned=(mask==7&&choice==0);
 assert(bits[FLAG_WEYARD_LALIVERO_ORDER_WITNESS]==earned);
 assert(!bits[FLAG_WEYARD_LALIVERO_ORDER_REQUEST]&&!bits[FLAG_WEYARD_LALIVERO_ORDER_COPY]&&!bits[FLAG_WEYARD_LALIVERO_ORDER_REVOKED]&&!moves);
 if(earned){
  Lalivero_ResidentBeforeVenus();
  // A witnessed captain scene defers the actual revocation until the new farewell.
  Lalivero_WestSoldierAfterVenus();
  assert(!bits[FLAG_WEYARD_LALIVERO_ORDER_REQUEST]&&!bits[FLAG_WEYARD_LALIVERO_ORDER_REVOKED]&&!moves);
  bits[FLAG_WEYARD_LALIVERO_ORDER_REQUEST]=1; // partially completed legacy errand
  Lalivero_EastSoldierAfterVenus();assert(!bits[FLAG_WEYARD_LALIVERO_ORDER_COPY]);
  bits[FLAG_WEYARD_LALIVERO_ORDER_COPY]=1;
  Lalivero_WestSoldierAfterVenus();assert(!bits[FLAG_WEYARD_LALIVERO_ORDER_REVOKED]&&!moves);
  // Old saves already beyond farewell retain the original independent route.
  bits[FLAG_IODEM_FAREWELL_SEEN]=1;
  Lalivero_WestSoldierAfterVenus();assert(bits[FLAG_WEYARD_LALIVERO_ORDER_REVOKED]&&moves==3);
  Lalivero_WestSoldierAfterVenus();assert(moves==3);

 }
}
return 0;}
''')
