"""Local refuge quest: immutable unrelated runtime, real contribution and safe fallback."""
from pathlib import Path
import json, re, subprocess, sys
ROOT = Path(__file__).resolve().parents[2]
BASE = '4bef9ba1fe'
Q = 'games/tbs/src/scene/quest_caer_refuge.inc'

def old(p):
    return subprocess.check_output(['git', 'show', f'{BASE}:{p}'], cwd=ROOT, text=True)

def read(p): return (ROOT/p).read_text()

def test_scope():
    files = set(subprocess.check_output(['git','diff','--name-only',BASE,'--','games/tbs'], cwd=ROOT, text=True).splitlines())
    assert files <= {Q,'games/tbs/include/flags.h','games/tbs/text/en.po','games/tbs/src/scene/northroad.c','games/tbs/src/scene/northroad_scene_tables.inc'}
    p = 'games/tbs/src/scene/northroad.c'
    assert read(p).replace('#include "quest_caer_refuge.inc"\n','',1) == old(p)
    p = 'games/tbs/src/scene/northroad_scene_tables.inc'
    t = read(p)
    lines=[line for line in t.splitlines(True) if 'FLAG_CAER_REFUGE_SHELTERED' in line or 'QuestCaerRefuge_Talk' in line]
    assert len(lines)==3
    assert all(t.index(line) > t.index('static struct ActorTemplate sNorthroadCaerVarethIn06Actors') and t.index(line) < t.index('/* NorthroadCaerVarethIn07') for line in lines)
    for line in lines: t=t.replace(line,'',1)
    assert t == old(p)
    p = 'games/tbs/text/en.po'
    assert read(p).startswith(old(p).rstrip('\n')+'\n')
    assert len(re.findall(r'^msgctxt "MsgCaerRefuge',read(p),re.M))==10
    p = 'games/tbs/include/flags.h'
    assert '#define FLAG_CAER_REFUGE_SHELTERED' in read(p)
    assert len(re.findall(r'^#define\s+\w+\s+0xbae\b',read(p),re.M)) == 1
    assert '0xbae' not in old(p)

def test_transaction_and_fallback():
    q = read(Q)
    assert q.index('GameFlag_Get(FLAG_CAER_REFUGE_SHELTERED)') < q.index('GameFlag_Get(FLAG_VARETHIA_HEARING_ADMITTED)')
    assert q.count('Party_AdjustCoins(-30);') == 1
    assert q.count('GameFlag_Set(FLAG_CAER_REFUGE_SHELTERED);') == 2
    assert 'if (gSaveBlock.coins >= 30)' in q and 'MsgCaerRefugeDecline' in q and 'MsgCaerRefugeShort' in q
    assert 'MsgCaerVarethCaerVarethIn06' in q
    assert 'FLAG_ELDERMERE_LEVY_NAMED' in q and 'MsgCaerRefugeNamed' in q and 'MsgCaerRefugeSealed' in q
    assert 'SPEAKER_PORTRAIT_LEFT' in q

def test_quest_model():
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/quest'))
    import quest_factory
    cfg=json.loads(read('docs/quests/caer_refuge.json'))
    paths=quest_factory.simulate_paths(cfg)
    for path in ('golden','decline'):
        assert paths[path]['final'].flags=={'sheltered'} and paths[path]['final'].coins==70
    assert paths['decline']['visits'][0]['after'].coins==100


def test_court_relief_live_c_flow():
    """Compile the actual local keeper/resident handlers with a mocked engine."""
    from test_pass295_continuity import run_c
    source = read(Q)
    flags = sorted(set(re.findall(r'FLAG_\w+', source)))
    msgs = sorted(set(re.findall(r'Msg\w+', source)))
    run_c('''#include <assert.h>
    typedef int s32;
    enum {''' + ','.join(flags) + ''',FLAG_COUNT};
    enum {''' + ','.join(msgs) + ''',MSG_COUNT};
    enum {ACTOR_PARTY_LEADER=1,SPEAKER_WINDOW_BOTTOM_BAND=256,SPEAKER_PORTRAIT_LEFT=512};
    static struct {int coins;} gSaveBlock;
    static int bits[FLAG_COUNT],seen[MSG_COUNT],msg,ask,answer,starts,ends,payments;
    static int GameFlag_Get(int f){return bits[f];}
    static void GameFlag_Set(int f){bits[f]=1;}
    static void Event_Start(void){starts++;}
    static void Event_End(void){ends++;}
    static void Event_SetMessageId(int m){msg=m;}
    static void Event_ShowMessageAndWait(int actor,int mode){seen[msg]++;}
    static void Event_OpenMessage(int actor,int mode){seen[msg]++;}
    static int Event_AskYesNoWithActorAnimation(int actor,int mode){ask++;return answer?0:1;}
    static void Party_AdjustCoins(int n){payments++;gSaveBlock.coins+=n;}
    ''' + source + '''
    int main(void){
      int purses[]={0,29,30,100};
      for(int mask=0;mask<32;mask++) for(int i=0;i<4;i++) for(int yes=0;yes<2;yes++){
        for(int f=0;f<FLAG_COUNT;f++)bits[f]=0;
        for(int m=0;m<MSG_COUNT;m++)seen[m]=0;
        int admitted=!!(mask&1),reported=!!(mask&2),heard=!!(mask&4);
        int sheltered=!!(mask&8),named=!!(mask&16),coins=purses[i];
        int relief=!sheltered&&admitted&&reported&&heard;
        int offer=!sheltered&&!relief&&admitted&&coins>=30;
        int paid=offer&&yes,final=sheltered||relief||paid;
        bits[FLAG_VARETHIA_HEARING_ADMITTED]=admitted;
        bits[FLAG_VARETHIA_RETURN_REPORTED]=reported;
        bits[FLAG_CAER_TESTIMONY_HEARD]=heard;
        bits[FLAG_CAER_REFUGE_SHELTERED]=sheltered;
        bits[FLAG_ELDERMERE_LEVY_NAMED]=named;
        ask=starts=ends=payments=0;answer=yes;gSaveBlock.coins=coins;
        QuestCaerRefuge_TalkKeeper(8);
        assert(starts==1&&ends==1&&ask==offer&&payments==paid);
        assert(gSaveBlock.coins==coins-30*paid);
        assert(bits[FLAG_CAER_REFUGE_SHELTERED]==final);
        assert(seen[MsgCaerRefugeCourtGrain]==relief);
        assert(seen[MsgCaerRefugeAfter]==sheltered);
        assert(seen[MsgCaerRefugeAccepted]==paid);
        assert(seen[MsgCaerRefugeDecline]==(offer&&!yes));
        assert(seen[MsgCaerRefugeShort]==(!sheltered&&!relief&&admitted&&coins<30));
        assert(seen[MsgCaerVarethCaerVarethIn06]==(!sheltered&&!admitted));
        if(final){
          QuestCaerRefuge_TalkKeeper(8);
          QuestCaerRefuge_TalkResident(9);
          assert(payments==paid&&gSaveBlock.coins==coins-30*paid);
          assert(seen[MsgCaerRefugeCourtGrain]==relief);
          assert(seen[MsgCaerRefugeNamed]==named&&seen[MsgCaerRefugeSealed]==!named);
          assert(seen[MsgCaerRefugeThanks]==1);
        }else{
          QuestCaerRefuge_TalkResident(9);
          assert(!seen[MsgCaerRefugeThanks]);
        }
        assert(starts==ends);
      }
      return 0;
    }''')
