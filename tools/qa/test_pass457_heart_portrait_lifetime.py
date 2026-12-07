"""Heart's active portrait stays visible until message acknowledgement."""
from test_pass295_continuity import ROOT, run_c
from test_pass457_xian_aftercare import entries, validate
import json,subprocess

def test_heart_portrait_lifetime():
    s=(ROOT/'games/tbs/src/overworld/event_commands/messages.c').read_text()
    body=s[s.index('void Event_ShowMessageAndWait('):s.index('/// The event command "show message and wait"')]
    run_c('''#include <assert.h>
typedef int s32;typedef unsigned u32;
enum{FLAG_DARK_HEART_SPEAKING,KEY_SELECT=1,KEY_R=2,KEY_L=4,KEY_A=8};
struct Window{int dummy;};static struct Window win;
struct FieldWork{int fastForward;};static struct FieldWork work,*gFieldWork=&work;
static int heart,frames,closed,closeCount,closeFrame,deadline,gKeysHeld;
static int GameFlag_GetFar(int f){assert(f==FLAG_DARK_HEART_SPEAKING);return heart;}
static struct Window* FieldMessage_ShowAtActor(int a,int f){(void)a;(void)f;return &win;}
static void WaitFrames(int f){frames+=f;}
static int Actor_ReadActiveValue(int a){return a+20;}
static int Scene_FindActorTemplate(int a){(void)a;return 0;}
static void Portrait_CloseWindowFar(int a){assert(a==29);closeCount++;closeFrame=frames;}
static int Window_IsClosedFar(struct Window *w){assert(w==&win);return closed||frames>=deadline;}
static void TextPrinter_CloseFinishedWindowsFar(void){closed=1;}
'''+body+'''
int main(void){for(heart=0;heart<=1;heart++)for(int ff=0;ff<2;ff++)for(int timeout=0;timeout<2;timeout++){work.fastForward=ff;frames=closed=closeCount=closeFrame=gKeysHeld=0;deadline=timeout?9999:10;Event_ShowMessageAndWait(9,0);assert(closeCount==1);assert(closeFrame==(!heart||ff?1:(timeout?602:10)));assert(frames== (ff?2:(timeout?603:11)));}return 0;}
''')

def test_karagol_original_dialogue():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
    for i in ('07589','07601'):
        row=rows[i];assert old[i]==(row['context'],row['original']);assert new[i]==(row['context'],row['revised'].replace('\n',r'\n'));validate(i,old[i][1],new[i][1]);assert old[i]!=new[i]
