"""Round185: three-town delivery and conditional payoff, preserve event and flag ownership."""
import json,sys
from pathlib import Path
from test_pass295_continuity import ROOT, run_c, section
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'))
import eventforge

def test_eventforge_choreography():
    for town,actor in [('tolbi','ACTOR_TOLBI_SARAH'),('lalivero','ACTOR_LALIVERO_SARAH')]:
        plan=json.loads((ROOT/f'docs/sarah/{town}-road-watch-round185.json').read_text())
        assert not eventforge.check(plan)
        c=eventforge.to_c(plan).split('  Event_Start();\n')[1].split('  Event_End();')[0]
        for beat in plan['beats']:
            if 'say' in beat:
                speaker,msg=beat['say'],beat['msg']
                c=c.replace(f'  Event_SetMessageId({msg});\n  Event_ShowMessageAndWait({speaker}, 0);',f'  SARAH_ISAAC_SAYS({msg});' if speaker=='ACTOR_PARTY_LEADER' else f'  SARAH_SAYS({speaker}, {msg});')
        src=(ROOT/f'games/tbs/src/scene/{town}.c').read_text()
        assert ''.join('  '+l+'\n' for l in c.splitlines()) in src

def test_tolbi_relay_exact_branch():
    src=section('tolbi.c','  // Eventforge: docs/sarah/tolbi-road-watch-round185.json.', '  Tolbi_SarahUpperTrace();')
    run_c('''#include <assert.h>
enum {FLAG_WEYARD_SARAH_XIAN_WATCH,FLAG_WEYARD_SARAH_XIAN_WATCH_RELAYED};
enum {MsgSarahXianRelayIsaac,MsgSarahXianRelayAnswer,MsgSarahXianRelayPlan};
enum {ACTOR_PARTY_LEADER,ACTOR_TOLBI_SARAH};
static int f[2], n;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){assert(x==1); f[x]=1;}
static void Actor_FaceActor(int a,int b,int t){assert(a==1&&b==0&&t==0);}
static void Event_WaitFrames(int t){assert(t==8);}
#define SARAH_ISAAC_SAYS(m) (assert(n==0&&(m)==n),n++)
#define SARAH_SAYS(a,m) (assert((a)==1&&(m)==n),n++)
static void visit(void){'''+src+'''}
int main(void){for(int earned=0;earned<2;earned++)for(int relayed=0;relayed<2;relayed++){
 f[0]=earned;f[1]=relayed;n=0;visit();visit();assert(n==3*(earned&&!relayed));assert(f[1]==(earned||relayed));
}return 0;}
''')
