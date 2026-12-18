"""Round 144: actual optional dialogue branch tests; no native acceptance."""
from test_pass295_continuity import ROOT, SC, section, run_c
import re


def test_other_world_recall_is_earned_in_lamakan_not_lalivero():
    body = section('lamakan_desert.c', 'static void LamakanDesert_AshJennaFinale(void) {', '  GameFlag_Clear(FLAG_DARK_ASH_JENNA_LAMAKAN_HERE);')
    assert body.index('Event_SetMessageId(MsgDarkFinaleJenna3);') < body.index('Event_SetMessageId(MsgDarkFinaleJennaThreat);') < body.index('GameFlag_Set(FLAG_DARK_FINALE_DONE);')
    assert 'Event_SetMessageId(MsgDarkFinaleJenna3);\n  LamakanDesert_AshJennaSays();' in body
    assert 'Event_SetMessageId(MsgDarkFinaleJennaThreat);\n  LamakanDesert_AshJennaSays();' in body
    setters = [p for p in SC.rglob('*') if p.suffix in ('.c', '.inc') and 'GameFlag_Set(FLAG_DARK_FINALE_DONE)' in p.read_text(errors='replace')]
    assert setters == [SC / 'lamakan_desert.c']
    gate = section('umbral_rift.c', '  if (GameFlag_Get(FLAG_DARK_FINALE_DONE) != 0) {', '  if (GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN) != 0) {')
    run_c('''#include <assert.h>
enum {FLAG_DARK_FINALE_DONE, FLAG_DARK_ASH_JENNA_LALIVERO, ACTOR_PARTY_LEADER, ACTOR_RIFT_MYSTERY, MsgDarkRiftPre003, MsgDarkRiftPre004};
static int flags[2], n;
static int GameFlag_Get(int f){return flags[f];}
static void UmbralRift_Say(int m,int a){assert(m==(n?MsgDarkRiftPre004:MsgDarkRiftPre003));assert(a==(n?ACTOR_RIFT_MYSTERY:ACTOR_PARTY_LEADER));n++;}
static void recall(void){\n'''+gate+'''}
int main(void){for(int f=0;f<2;f++)for(int l=0;l<2;l++){flags[0]=f;flags[1]=l;n=0;recall();assert(n==2*f);}return 0;}
''')


def test_trace_exchange_requires_both_reads():
    gate=section('umbral_rift.c', '  if (GameFlag_Get(FLAG_RIFT_WEST_TRACE_READ) &&', '  // Heart confronts the face')
    run_c('''#include <assert.h>
enum{FLAG_RIFT_WEST_TRACE_READ,FLAG_RIFT_EAST_TRACE_READ,ACTOR_PARTY_LEADER,ACTOR_RIFT_MYSTERY,ACTOR_RIFT_HEART,MsgRiftTraceIsaac,MsgRiftTraceMystery,MsgRiftTraceHeart};
static int flags[2],n;
static int GameFlag_Get(int f){return flags[f];}
static void UmbralRift_Say(int m,int a){assert(m==MsgRiftTraceIsaac+n);assert(a==ACTOR_PARTY_LEADER+n);n++;}
static void exchange(void){\n'''+gate+'''}
int main(void){for(int w=0;w<2;w++)for(int e=0;e<2;e++){flags[0]=w;flags[1]=e;n=0;exchange();assert(n==3*w*e);}return 0;}
''')


def test_lamakan_lines_really_reveal_another_world():
    from pathlib import Path
    text=(ROOT/'games/tbs/text/en.po').read_text()
    def message(ctx):
        return next(b for b in text.split('\n\n') if f'msgctxt "{ctx}"' in b)
    assert 'The ones from my world.' in message('MsgDarkFinaleJenna3')
    assert 'My world was destroyed.' in message('MsgDarkFinaleJennaThreat')
