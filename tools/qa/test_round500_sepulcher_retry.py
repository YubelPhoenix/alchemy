"""R500: native memorial reward retry does not repeat earned discovery."""
import json
import sys
from round_source_scope import ROOT, at, function
from test_pass295_continuity import run_c

BASE='654314fc6cd36db45bab7f2389b582ee228cb2a1'
P='games/tbs/src/scene/quest_sepulcher.inc'

def test_other_handlers_unchanged():
    old=at(BASE,P); new=(ROOT/P).read_text()
    name='QuestSepulcher_TalkMemorial'
    assert old.replace(function(old,name),'')==new.replace(function(new,name),'')
    txt='games/tbs/text/en.po'
    before='msgctxt "MsgSepulcherFull"\nmsgid "13433"\nmsgstr "There is no room\\nin our packs.{end_wait}"'
    after='msgctxt "MsgSepulcherFull"\nmsgid "13433"\nmsgstr "The Psy Crystal can wait.\\nWe need room in our packs.{end_wait}"'
    assert at(BASE,txt).count(before)==1
    # Historical R500 must have changed only its own message; later rounds may append dialogue.
    assert at('2180ffaf40383af5a96a67d0780a2b5d1ef493d8',txt)==at(BASE,txt).replace(before,after)
    assert (ROOT/txt).read_text().count(after)==1
    assert before not in (ROOT/txt).read_text()


def test_source_handler_all_states():
    src=function((ROOT/P).read_text(),'QuestSepulcher_TalkMemorial')
    run_c('''#include <assert.h>
typedef int s32;
enum {FLAG_SEPULCHER_WEIGHT, FLAG_SEPULCHER_PROOF, FLAG_SEPULCHER_REWARDED};
enum {MsgSepulcherAgain=1, MsgSepulcherMemorial, MsgSepulcherIsaacMemorial, MsgSepulcherMemorialEnd, MsgSepulcherFull, MsgSepulcherMemorialLocked, MsgSepulcherMemorialReceived};
enum {ACTOR_PARTY_LEADER=0, ITEM_PSY_CRYSTAL=186};
enum {MUS_TREASURE_FOUND=83};
static int flags[3], full, result, log[8], n, calls, starts, ends,sounds;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void Event_Start(void){starts++;}
static void Event_End(void){ends++;}
static void QuestSepulcher_Say(int actor,int msg){assert(actor==8||actor==0);log[n++]=msg;}
static void FieldMessage_Show(int msg,int mode){assert(mode==1);log[n++]=msg;}
static void Sound_PlaySong(int song){assert(song==83);sounds++;}
static int PartyInventory_Add(int item){assert(item==186);calls++;return full?-1:result;}
'''+src+'''
int main(void){for(int w=0;w<2;w++)for(int p=0;p<2;p++)for(int r=0;r<2;r++)for(int b=0;b<2;b++)for(int ok=0;ok<2;ok++){
flags[0]=w;flags[1]=p;flags[2]=r;full=b;result=ok?0:-1;n=calls=starts=ends=sounds=0;
QuestSepulcher_TalkMemorial(8);assert(starts==1&&ends==1&&flags[0]==w);
if(r){assert(n==1&&log[0]==MsgSepulcherAgain&&calls==0&&flags[1]==p&&flags[2]==1);}
else if(!w){assert(n==1&&log[0]==MsgSepulcherMemorialLocked&&calls==0&&flags[1]==p&&flags[2]==0);}
else {assert(flags[1]==1&&flags[2]==(!b&&ok)&&calls==1);assert(n==(!p?3:0)+1);if(!p)assert(log[0]==MsgSepulcherMemorial&&log[1]==MsgSepulcherIsaacMemorial&&log[2]==MsgSepulcherMemorialEnd);assert(log[n-1]==((b||!ok)?MsgSepulcherFull:MsgSepulcherMemorialReceived));assert(sounds==(!b&&ok));}
}return 0;}
''')

def test_actual_quest_factory_model():
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/quest'))
    from quest_factory import State,visit
    cfg=json.loads((ROOT/'docs/quests/sepulcher.json').read_text())
    block=next(n for n in cfg['npcs'] if n['name']=='memorial')
    state=State(flags=['weight']);state.bag_full=True
    state,info=visit(block,state,lambda _:True)
    assert info['messages']==['memorial','isaac_memorial','memorial_end','full'] and 'proof' in state.flags and 'rewarded' not in state.flags
    state,info=visit(block,state,lambda _:True);assert info['messages']==['full'] and not info['awards']
    state.bag_full=False;state,info=visit(block,state,lambda _:True)
    assert info['messages']==[] and state.items=={'ITEM_PSY_CRYSTAL':1} and 'rewarded' in state.flags
    state,info=visit(block,state,lambda _:True);assert info['messages']==['again'] and state.items=={'ITEM_PSY_CRYSTAL':1}
