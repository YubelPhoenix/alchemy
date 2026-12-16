"""Round193 optional Sanctum feedback; exact C callback, live flag progression and narrow scope."""
import re,subprocess,sys
from pathlib import Path
from test_pass295_continuity import ROOT,run_c
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/battleforge'))
import battleforge as bf
BASE='e92a5e639bae'
P='games/tbs/src/scene/forbidden_sanctum.inc'
TEXT='games/tbs/text/en.po'
SCENE=(ROOT/P).read_text()

def base(path):
    return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)

def test_exact_scope_and_new_text():
    old=base(P)
    start='static void ForbiddenSanctum_Respond('
    stop='static void ForbiddenSanctum_Frost('
    assert SCENE.split(start)[0]==old.split(start)[0]
    assert SCENE[SCENE.index(stop):].replace('    FieldMessage_Show(MsgWeyardSanctumWardenWarning,1);\n','',1)==old[old.index(stop):]
    # Historical append-only assertion belongs to its original delivery.
    po=subprocess.check_output(['git','show','8416490854:'+TEXT],cwd=ROOT,text=True)
    prior=base(TEXT)
    for msg in ("11399", "12743", "12789"):
        pat=rf'(msgid "{msg}"\nmsgstr ")[^\n]*"'
        po=re.sub(pat,lambda m:re.search(pat,prior)[0],po)
    assert po.startswith(prior)
    additions=re.findall(r'msgctxt "(MsgWeyardSanctum\w+)"\nmsgid "(\d+)"\nmsgstr "(.*?)"',po[len(prior):])
    assert len(additions)==6 and [int(x[1]) for x in additions]==list(range(13243,13249))
    for key,_,text in additions:
        lines=text.removesuffix('{end_wait}').split('\\n')
        assert len(lines)<=3 and all(len(line)<=27 for line in lines)
        assert key in SCENE

def test_current_rite_clues():
    po=(ROOT/TEXT).read_text()
    for key in ('Inscription','RevealHint','RetryWater'):
        match=re.search(r'msgctxt "MsgWeyardSanctum'+key+r'"\nmsgid "(\d+)"\nmsgstr "(.*?)"',po)
        assert match
        for page in match[2].removesuffix('{end_wait}').split('{page_break}'):
            lines=page.split(r'\n')
            assert len(lines)<=3 and all(len(line)<=27 for line in lines)
    assert 'Break the order and all' in po
    assert 'Stand within the circle.' in po
    assert 'Return to the west pool.' in po

def test_feedback_exact_native_callback():
    body=SCENE[SCENE.index('static void ForbiddenSanctum_ApplySeal'):SCENE.index('static void ForbiddenSanctum_Frost')]
    names=sorted(set(re.findall(r'MsgWeyardSanctum\w+',body)))
    run_c('''#include <assert.h>
#include <string.h>
typedef int s32;typedef short s16;
enum{FLAG_FORBIDDEN_FROST,FLAG_FORBIDDEN_GROWTH,FLAG_FORBIDDEN_MOVE,FLAG_FORBIDDEN_OPEN};
enum{SE_WARP};
'''+ 'enum{'+','.join(names)+'};\n'+'''
static int f[4],sound,depth,message,shows;
static int GameFlag_Get(int x){return f[x];}
static void GameFlag_Set(int x){f[x]=1;}
static void GameFlag_Clear(int x){f[x]=0;}
static void MapGrid_CopyMetatileCellsRect(int x,int y,int w,int h,int dx,int dy){(void)x;(void)y;(void)w;(void)h;(void)dx;(void)dy;}
static void Sound_PlaySong(int x){assert(x==SE_WARP);sound++;}
static void Event_Start(void){assert(depth++==0);}
static void Event_End(void){assert(depth--==1);}
static void FieldMessage_Show(int m,int w){assert(depth==1&&w==1);shows++;message=m;}
'''+body+'''
int main(void){
  int expected[]={MsgWeyardSanctumWaterAnswer,MsgWeyardSanctumSeedAnswer,MsgWeyardSanctumStoneAnswer,MsgWeyardSanctumOpen};
  for(int stage=0;stage<=4;stage++) for(int circle=0;circle<4;circle++){
    memset(f,0,sizeof(f));for(int i=0;i<stage;i++)f[i]=1;
    int before=sound,seen=shows;
    ForbiddenSanctum_Respond(circle);
    assert(!depth&&shows==seen+1);
    if(stage==4){assert(message==MsgWeyardSanctumAlreadyOpen&&sound==before);for(int i=0;i<4;i++)assert(f[i]);}
    else if(circle==stage){assert(message==expected[circle]&&sound==before+1);for(int i=0;i<4;i++)assert(f[i]==(i<=stage));}
    else{assert(message==MsgWeyardSanctumRetryWater&&sound==before);for(int i=0;i<4;i++)assert(!f[i]);}
  }
  memset(f,0,sizeof(f));for(int i=0;i<4;i++)ForbiddenSanctum_Respond(i);assert(f[3]);
  return 0;
}''')

def test_warden_warning_corresponds_to_actual_formation():
    data=bf.load();f=data['enemies'][178]['fields']
    assert 127 in f['abilities'] and data['formations'][410]['fields']['memberIds']==[178]
    assert f['turns']==2 and f['hp']==5200
    assert not bf.allocation(data)['problems']
    assert SCENE.index('FieldMessage_Show(MsgWeyardSanctumWardenWarning,1)')<SCENE.index('Event_SetMessageId(MsgWeyardSanctumGuardianChoice)')<SCENE.index('Event_AskYesNoWithActorAnimation')
