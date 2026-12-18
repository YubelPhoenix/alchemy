"""Independent royal trial: exact allocation and all victory-latch inputs."""
import sys,re
from round_source_scope import ROOT,at,function
from test_pass295_continuity import run_c
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/battleforge'),str(ROOT/'tools/ashfall_devkit/map_factory')]
import battleforge as bf
import allocation_registry as ar
import mapfab as m
Q='games/tbs/src/scene/quest_sepulcher.inc'
BASE='957cc60200'

def test_royal_trial_allocation_and_placement():
    d=bf.load();assert not ar.check(d,bf.TBS)
    assert d['formations'][429]['fields']['memberIds']==[191]
    assert d['zones'][129]['fields']['enemies']==[429]
    e=d['enemies'][191]['fields'];assert e['hp']==4400 and e['turns']==2
    assert e['abilities']==[106,'ABILITY_ATTACK',5,'ABILITY_ATTACK',127,164,'ABILITY_ATTACK',4]
    s=m.Source.get('fab_sepulcher_f2')
    for x,y in [(53,7),(53,8),(53,9),(55,7),(55,9)]:assert s.cell(0,x,y)[1:]==(0,0)
    assert (ROOT/'games/tbs/src/overworld/overworld/sequence_manager.c').read_text().count('GameFlag_ClearFar(FLAG_SEPULCHER_GUARD_PENDING);')==1
    f=(ROOT/'games/tbs/include/flags.h').read_text()
    for v in ['0xbf0','0xbf1']:assert len(re.findall(r'^#define FLAG_\w+ '+v+r'$',f,re.M))==1

def test_original_quest_and_prologue_unchanged():
    a=at(BASE,Q);b=(ROOT/Q).read_text()
    for name in ['StateDescent','StateInner','TryDescent','ForceWeight','TalkEast','TalkWest','TalkRam','Socket','SettleSocket']:
        name='QuestSepulcher_'+name;assert function(a,name)==function(b,name)
    # Offering and memorial are now tested against actual inventory semantics
    # in test_round623_sepulcher_sockets and test_round500_sepulcher_retry.
    for path in ['games/tbs/src/scene/another_vale.c','games/tbs/src/battle/another_vale_battle.c','games/tbs/src/scene/import/another_vale.s']:
        assert at(BASE,path)==(ROOT/path).read_text()

def test_victory_latch_actual_c():
    src=function((ROOT/Q).read_text(),'QuestSepulcher_RestoreGuardian')
    run_c('''#include <assert.h>
typedef int s32;
enum {FLAG_SEPULCHER_GUARD_PENDING,FLAG_SEPULCHER_GUARD_WON,FLAG_KEEP_PARTY_POSITION,FLAG_SEPULCHER_PROOF,FLAG_SEPULCHER_WEST_SOCKET,FLAG_SEPULCHER_EAST_SOCKET};
enum {ACTOR_PARTY_LEADER=0,SEPULCHER_GUARD_ACTOR=12,SEPULCHER_GUARD_RETURN=3,SEPULCHER_GUARD_X=856,SEPULCHER_GUARD_Z=120};
#define PIXELS(x) (x)
struct Axis {struct {int pixel;} part;};
struct Actor {struct Axis x,z;};
static struct Actor leader;
static struct {int entrance,sequenceResult;} gSaveBlock;
static int flags[6],released,moved;
static int GameFlag_Get(int f){return flags[f];}
static void GameFlag_Set(int f){flags[f]=1;}
static void GameFlag_Clear(int f){flags[f]=0;}
static struct Actor *Actor_GetById(int a){assert(a==0);return &leader;}
static void Actor_ReleaseById(int a){assert(a==12);released++;}
static void Actor_SetPosition(int a,int x,int z){assert(a==0&&x==856&&z==152);moved++;}
static void MapGrid_CenterOnFollowedPoint(void){}
'''+src+'''
int main(void){for(int p=0;p<2;p++)for(int k=0;k<2;k++)for(int e=0;e<2;e++)for(int v=0;v<2;v++)for(int proof=0;proof<2;proof++)for(int w=0;w<2;w++)for(int east=0;east<2;east++)for(int old=0;old<2;old++){
flags[0]=p;flags[1]=0;flags[2]=k;flags[3]=proof;flags[4]=w;flags[5]=east;gSaveBlock.entrance=e?3:2;gSaveBlock.sequenceResult=v;leader.x.part.pixel=old?856:888;leader.z.part.pixel=old?120:152;released=moved=0;
QuestSepulcher_RestoreGuardian();int win=p&&!k&&e&&v&&proof&&w&&east;
assert(!flags[0]&&flags[1]==win&&released==win&&moved==(!win&&old));
assert(flags[3]==proof&&flags[4]==w&&flags[5]==east);
}return 0;}
''')


def test_record_court_actual_c():
    """The optional trial exposes a clue; the existing quests remain fallbacks."""
    source=(ROOT/'games/tbs/src/scene/quest_sepulcher_record.inc').read_text()
    flags=sorted(set(re.findall(r'FLAG_\w+',source)))
    messages=sorted(set(re.findall(r'Msg\w+',source)))
    run_c('''#include <assert.h>
    typedef int s32;
    enum {'''+','.join(flags)+''',FLAG_COUNT};
    enum {'''+','.join(messages)+''',MSG_COUNT};
    enum {ACTOR_PARTY_LEADER=1,SPEAKER_WINDOW_BOTTOM_BAND=256,SPEAKER_PORTRAIT_LEFT=512};
    static int bits[FLAG_COUNT],seen[MSG_COUNT],msg,starts,ends,offer,registrar;
    static int GameFlag_Get(int f){return bits[f];}
    static void GameFlag_Set(int f){bits[f]=1;}
    static void Event_Start(void){starts++;}
    static void Event_End(void){ends++;}
    static void Event_SetMessageId(int m){msg=m;}
    static void Event_ShowMessageAndWait(int actor,int mode){
      assert(actor&SPEAKER_WINDOW_BOTTOM_BAND);seen[msg]++;
      if(msg==MsgSepulcherRecordIsaac||msg==MsgSepulcherRecordCourtIsaac)
        assert(actor==(ACTOR_PARTY_LEADER|SPEAKER_WINDOW_BOTTOM_BAND|SPEAKER_PORTRAIT_LEFT));
    }
    static void QuestSepulcher_TalkOffering(int actor){assert(actor==10);offer++;}
    static void QuestCaerTestimony_TalkRegistrar(int actor){assert(actor==8);registrar++;}
    '''+source+'''
    int main(void){
      const int required[]={FLAG_VARETHIA_HEARING_ADMITTED,FLAG_DUNRATH_RECORDS_RECORD,
        FLAG_HOLLOW_CROWN_PROOF,FLAG_SEPULCHER_PROOF,FLAG_SEPULCHER_WEST_SOCKET,
        FLAG_SEPULCHER_EAST_SOCKET,FLAG_SEPULCHER_GUARD_WON};
      for(int mask=0;mask<1024;mask++){
        for(int f=0;f<FLAG_COUNT;f++)bits[f]=0;
        for(int m=0;m<MSG_COUNT;m++)seen[m]=0;
        for(int i=0;i<7;i++)bits[required[i]]=!!(mask&(1<<i));
        int all=(mask&127)==127,report=!!(mask&128),read=!!(mask&256),filed=!!(mask&512);
        bits[FLAG_VARETHIA_RETURN_REPORTED]=report;
        bits[FLAG_SEPULCHER_RECORD_READ]=read;bits[FLAG_SEPULCHER_RECORD_FILED]=filed;
        starts=ends=offer=registrar=0;
        QuestSepulcherRecord_TalkWesternSeal(10);
        int discover=all&&!read;read=read||discover;
        assert(bits[FLAG_SEPULCHER_RECORD_READ]==read);
        assert(seen[MsgSepulcherRecordOrder]==discover&&seen[MsgSepulcherRecordIsaac]==discover);
        assert(offer==!discover);
        QuestSepulcherRecord_TalkWesternSeal(10);
        assert(offer==2-discover&&seen[MsgSepulcherRecordOrder]==discover);
        QuestSepulcherRecord_TalkRegistrar(8);
        int again=read&&filed&&report,first=!again&&read&&report&&all;
        assert(seen[MsgSepulcherRecordCourtAgain]==again);
        assert(seen[MsgSepulcherRecordCourtIsaac]==first&&seen[MsgSepulcherRecordCourtFindings]==first);
        assert(bits[FLAG_SEPULCHER_RECORD_FILED]==(filed||first));
        assert(registrar==(!again&&!first));
        QuestSepulcherRecord_TalkRegistrar(8);
        assert(seen[MsgSepulcherRecordCourtFindings]==first);
        assert(starts==ends);
        for(int i=0;i<7;i++)assert(bits[required[i]]==!!(mask&(1<<i)));
        assert(bits[FLAG_VARETHIA_RETURN_REPORTED]==report);
      }
      return 0;
    }''')
