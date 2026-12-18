"""Persist Heart's existing decision; preserve legacy saves, independent survey and duel."""
import re, json
from round_source_scope import ROOT,at,function
from test_pass295_continuity import run_c
BASE='de3536b330'
PO='games/tbs/text/en.po'

def test_exact_append_and_flag_allocation():
    p=at("113658d41e",PO); old=at(BASE,PO)
    assert p.startswith(old)
    tail=p[len(old):]
    assert (ROOT/PO).read_text().endswith(tail)
    rows=re.findall(r'msgctxt "(\w+)"\nmsgid "(\d+)"\nmsgstr "(.*?)"',tail)
    assert [(n,i) for n,i,_ in rows]==[('MsgHeartConfidenceKeptRecall','13672'),('MsgHeartConfidenceDeclinedRecall','13673')]
    for _,_,s in rows:
        for page in s.removesuffix('{end_wait}').split('{page_break}'):
            lines=page.split(r'\n'); assert len(lines)<=3 and max(map(len,lines))<=27
    f='games/tbs/include/flags.h';oldf=at(BASE,f);newf=(ROOT/f).read_text();assert newf.startswith(oldf)
    for val in ('0xbce','0xbcf'):
        assert not re.search(r'\b'+val+r'\b',oldf,re.I)
        assert len(re.findall(r'\b'+val+r'\b',newf,re.I))==1

def test_native_route_dispatch_exhaustive():
    src=(ROOT/'games/tbs/src/scene/suhalla_desert.c').read_text()
    start=src.index('  if (GameFlag_Get(FLAG_WEYARD_HEART_RETURN)) {\n    Event_SetMessageId(MsgWeyardHeartReturnRecall);')
    end=src.index('  // The road duel',start)
    block=src[start:end]
    run_c('''#include <assert.h>
enum {FLAG_WEYARD_HEART_RETURN,FLAG_HEART_CONFIDENCE_KEPT,FLAG_HEART_CONFIDENCE_DECLINED};
enum {MsgWeyardHeartReturnRecall=1,MsgWeyardHeartReturnAnswer,MsgHeartConfidenceKeptRecall,MsgHeartConfidenceDeclinedRecall,MsgWeyardHeartIndependenceQuestion,MsgWeyardHeartIndependenceAnswer,ACTOR_PARTY_LEADER};
static int mask,n,m[8];
static int GameFlag_Get(int f){return !!(mask&(1<<f));}
static void Event_SetMessageId(int id){m[n++]=id;}
#define SPEAKER_WINDOW_BOTTOM_BAND 0xc000
static void Event_ShowMessageThenWait(int a,int b,int c){}
static void SuhallaDesert_HeartSays(int framing){assert(framing==0xc000);}
static void recall(void){
'''+block+'''}
int main(void){for(mask=0;mask<8;mask++){n=0;recall();if(!(mask&1)){assert(n==0);continue;}assert(n==4&&m[0]==MsgWeyardHeartReturnRecall&&m[2]==MsgWeyardHeartIndependenceQuestion&&m[3]==MsgWeyardHeartIndependenceAnswer);assert(m[1]==((mask&4)?MsgHeartConfidenceDeclinedRecall:((mask&2)?MsgHeartConfidenceKeptRecall:MsgWeyardHeartReturnAnswer)));}return 0;}
''')
    # The independent proof, encounter eligibility and battle/aftermath remain exact.
    old=at(BASE,'games/tbs/src/scene/suhalla_desert.c')
    assert src[:start]==old[:old.index('  if (GameFlag_Get(FLAG_WEYARD_HEART_RETURN)) {\n    Event_SetMessageId(MsgWeyardHeartReturnRecall);')]
    assert src[end:]==old[old.index('  // The road duel',old.index('MsgWeyardHeartReturnRecall')):]

def test_eventforge_plans_match_live_response():
    import sys
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'))
    import eventforge
    for n in ('kept','declined'):
        p=ROOT/f'tools/ashfall_devkit/scene/plans/round374-heart-{n}.json'
        cfg=json.loads(p.read_text());assert not eventforge.check(cfg)
        gen=eventforge.to_c(cfg); msg=cfg['beats'][0]['msg']
        assert f'Event_SetMessageId({msg});' in gen
        assert f'Event_SetMessageId({msg});' in (ROOT/'games/tbs/src/scene/suhalla_desert.c').read_text()
