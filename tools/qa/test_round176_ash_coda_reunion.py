"""Current-source regression for independent dock and Suhalla memories."""
import json, re, subprocess, sys
from pathlib import Path
from test_pass295_continuity import ROOT, run_c
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'))
import eventforge
from round_anchor import anchored
SC='games/tbs/src/scene/lalivero.c'
BASE='088e53fdbbd14eea3b17da7a52aa43b538fdd701'
def parts(s):
    a=s.index('static void Lalivero_TalkToAshJenna(void) {'); b=s.index('\nconst struct SceneEntrance',a)
    return s[:a],s[a:b],s[b:]
@anchored("39295a1d3dd164c1cddddcc1dab8885abab09c89")
def test_scope_and_generated_reaction():
    old=subprocess.check_output(['git','show',BASE+':'+SC],cwd=ROOT,text=True)
    a,b,c=parts(old); x,y,z=parts((ROOT/SC).read_text()); assert (a,c)==(x,z)
    assert re.findall(r'GameFlag_(?:Set|Clear)\([^)]*\)',b)==re.findall(r'GameFlag_(?:Set|Clear)\([^)]*\)',y)
    plan=json.loads((ROOT/'docs/ash_jenna/lalivero-round176-beats.json').read_text()); assert not eventforge.check(plan)
    actions=eventforge.to_c(plan).split('  Event_Start();\n')[1].split('  Event_End();')[0]
    assert actions in y
    for flag in ('FLAG_WEYARD_ASH_TOLBI_FALSE_LEAD','FLAG_WEYARD_ASH_CACHE_FOUND','FLAG_WEYARD_ASH_WARNING_DELIVERED','FLAG_WEYARD_GATE_HERB_GIVEN','FLAG_WEYARD_GATE_DRESSINGS_DELIVERED','FLAG_WEYARD_GATE_PLY_AID'):
        assert re.search(r'if \(GameFlag_Get\('+flag+r'\)\) \{',y)
@anchored("39295a1d3dd164c1cddddcc1dab8885abab09c89")
def test_conditional_reunion_and_legacy():
    _,body,_=parts((ROOT/SC).read_text()); flags=sorted(set(re.findall(r'FLAG_\w+',body))); msgs=sorted(set(re.findall(r'Msg\w+',body))); actors=sorted(set(re.findall(r'ACTOR_\w+',body)))
    run_c('''#include <assert.h>
    enum {'''+','.join(flags)+''',FLAG_COUNT}; enum {'''+','.join(msgs)+''',MSG_COUNT}; enum {'''+','.join(actors)+''',FACING_EAST};
    enum {SPEAKER_WINDOW_BOTTOM_BAND=256};
    static int bits[FLAG_COUNT], seen[MSG_COUNT],msg;
    static int GameFlag_Get(int f){return bits[f];} static void GameFlag_Set(int f){bits[f]=1;}
    static void Event_Start(void){} static void Event_End(void){} static void Event_WaitFrames(int n){}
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
