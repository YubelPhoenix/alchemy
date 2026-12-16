"""Keep the optional execution scoped and honor three independent memories."""
import json, re, subprocess, sys
from test_pass295_continuity import ROOT, run_c
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'))
import eventforge
SC='games/tbs/src/scene/lalivero.c'
BASE='562d2bddb97d8d45b3b84fcf6e9bb1dbc41d2459'
def parts(s):
    a=s.index('static void Lalivero_WitnessAjaExecution(void) {'); b=s.index("\n// The captain's death",a)
    return s[:a],s[a:b],s[b:]
def test_scope_and_generated_reaction():
    old=subprocess.check_output(['git','show',BASE+':'+SC],cwd=ROOT,text=True)
    a,b,c=parts(old); x,y,z=parts((ROOT/SC).read_text()); assert (a,c)==(x,z)
    assert re.findall(r'GameFlag_(?:Set|Clear)\([^)]*\)',b)==re.findall(r'GameFlag_(?:Set|Clear)\([^)]*\)',y)
    plan=json.loads((ROOT/'docs/aja/lalivero-round179-beats.json').read_text()); assert not eventforge.check(plan)
    actions=eventforge.to_c(plan).split('  Event_Start();\n')[1].split('  Event_End();')[0]
    assert actions in y
    assert 'captain->collisionFlags = 0;' in y and 'captain->sprite->flags = 0;' in y
    oldpo=subprocess.check_output(['git','show',BASE+':games/tbs/text/en.po'],cwd=ROOT,text=True)
    po=(ROOT/'games/tbs/text/en.po').read_text(); assert po.startswith(oldpo)
    new=po[len(oldpo):]; assert re.findall(r'msgid "(\d+)"',new)==['13205','13206','13207']
    for t in re.findall(r'msgstr (".*")',new):
        for page in json.loads(t).removesuffix('{end_wait}').split('{page_break}'):
            assert len(page.splitlines())<=3 and max(map(len,page.splitlines()))<=27

def test_execution_memory_matrix():
    _,body,_=parts((ROOT/SC).read_text()); flags=sorted(set(re.findall(r'FLAG_\w+',body))); msgs=sorted(set(re.findall(r'Msg\w+',body))); actors=sorted(set(re.findall(r'ACTOR_\w+',body)) - {'ACTOR_PRIORITY_UNDERFOOT'})
    run_c('''#include <assert.h>
    enum {'''+','.join(flags)+''',FLAG_COUNT}; enum {'''+','.join(msgs)+''',MSG_COUNT}; enum {'''+','.join(actors)+''',FACING_NORTH,ACTOR_PRIORITY_UNDERFOOT=8,SE_HEAVY_IMPACT,SPEAKER_WINDOW_ABOVE=0x4000,SPEAKER_PORTRAIT_LEFT=0x1000,SPEAKER_PORTRAIT_RIGHT=0x2000};
    struct Sprite {int flags,rotation;}; struct Actor {int collisionFlags,priorityFlags; struct Sprite *sprite;};
    static struct Sprite sprite; static struct Actor captain={1,0,&sprite};
    static int bits[FLAG_COUNT], seen[MSG_COUNT],msg,started,ended,impact;
    static int GameFlag_Get(int f){return bits[f];} static void GameFlag_Set(int f){bits[f]=1;}
    static void Event_Start(void){started++;} static void Event_End(void){ended++;} static void Event_WaitFrames(int n){}
    static void Actor_FaceActor(int a,int b,int c){} static struct Actor *Actor_GetById(int a){assert(a==ACTOR_WEYARD_CAPTAIN);return &captain;}
    static void Event_SetMessageId(int m){msg=m;} static void Event_ShowMessageAndWait(int a,int b){seen[msg]++;}
    static void Event_PlaySong(int n){assert(n==SE_HEAVY_IMPACT);impact++;}
    '''+body+'''
    int main(void){for(int mask=0;mask<8;mask++){
      for(int i=0;i<FLAG_COUNT;i++){bits[i]=0;}
      for(int i=0;i<MSG_COUNT;i++){seen[i]=0;}
      started=ended=impact=0;captain.collisionFlags=1;captain.priorityFlags=0;sprite.flags=1;
      int palace=!!(mask&1),command=!!(mask&2),kalay=!!(mask&4);
      bits[FLAG_WEYARD_AJA_SUPPLY_WITNESSED]=palace;bits[FLAG_WEYARD_AJA_COMMAND_WITNESSED]=command;bits[FLAG_WEYARD_AJA_ACCOUNT_RETURNED]=kalay;
      Lalivero_WitnessAjaExecution();
      assert(seen[MsgWeyardExecutionPalaceIsaac]==palace && seen[MsgWeyardExecutionPalaceAja]==palace && seen[MsgWeyardExecutionPalaceAfter]==palace);
      assert(seen[MsgWeyardExecutionIsaacKnown]==command && seen[MsgWeyardExecutionIsaacUnknown]==!command);
      assert(seen[MsgWeyardExecutionKalayIsaac]==kalay && seen[MsgWeyardExecutionKalayAja]==kalay);
      assert(seen[MsgWeyardExecutionAjaAfter]==1 && seen[MsgWeyardExecutionIsaacAfter]==1);
      assert(started==1 && ended==1 && impact==1 && captain.collisionFlags==0 && sprite.flags==0);
      assert(bits[FLAG_WEYARD_AJA_EXECUTION_WITNESSED] && bits[FLAG_WEYARD_AJA_SUPPLY_WITNESSED]==palace && bits[FLAG_WEYARD_AJA_ACCOUNT_RETURNED]==kalay && bits[FLAG_WEYARD_AJA_COMMAND_WITNESSED]==command);
      Lalivero_WitnessAjaExecution();assert(started==1&&ended==1&&impact==1);
    }return 0;}''')
