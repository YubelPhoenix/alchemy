"""Round189 private Heart return: explicit generated choreography and preserved scope."""
import json,re,subprocess,sys
from pathlib import Path
from test_pass295_continuity import ROOT,run_c,section
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'))
import eventforge
BASE='7b58288d3d81e9fb7b3e7ef9fb6cf8bc0b0e222c'

def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)

def test_scope_and_catalogue():
    from round_source_scope import at
    tip='225dc2afc8b6ab1014de72b2818e314410e24923'
    p='games/tbs/src/scene/kalay.c';before=old(p);after=at(tip,p)
    start=after.index('// Eventforge Round 189: separate');end=after.index('// A separate optional encounter on reentry.',start)
    restored=after[:start]+after[end:]
    a=restored.index('static void Kalay_TalkToTunnelHeart(void) {');b=restored.index('// A written report is local quest state',a)
    block=restored[a:b].replace('  Kalay_HeartReturnStage();\n','').replace('  Kalay_HeartReturnConfidence();\n','').replace('Kalay_HeartReturnSay(','Kalay_PairSay(').replace('Actor_FaceActor(ACTOR_TUNNEL_HEART, ACTOR_TUNNEL_GUARD, 8);','Actor_FaceActor(ACTOR_TUNNEL_HEART, ACTOR_TUNNEL_GUARD, 0);').replace('Actor_FaceActor(ACTOR_TUNNEL_GUARD, ACTOR_TUNNEL_HEART, 8);','Actor_FaceActor(ACTOR_TUNNEL_GUARD, ACTOR_TUNNEL_HEART, 0);',1)
    assert (restored[:a]+block+restored[b:]).replace('(actor & 0xfff)','actor')==before
    p='games/tbs/text/en.po';s=at(tip,p);prior=old(p);assert s.startswith(prior)
    entries=re.findall(r'msgctxt "(MsgHeartReturn\w+)"\nmsgid "(\d+)"\nmsgstr "(.*?)"',s[len(prior):]);assert len(entries)==5
    assert [int(e[1]) for e in entries]==list(range(13221,13226))
    for name,_,msg in entries:
        assert msg.endswith('{end_now}' if name=='MsgHeartReturnPlea' else '{end_wait}')
        for page in re.sub(r'\{end_(?:now|wait)\}','',msg).split('{page_break}'):
            lines=page.split(r'\n');assert len(lines)<=3 and max(map(len,lines))<=27

def test_eventforge_native_targets_and_branch():
    src=(ROOT/'games/tbs/src/scene/kalay.c').read_text();d=ROOT/'tools/ashfall_devkit/scene/plans'
    for name in ('confidence','stage-east','stage-west'):
        ev=json.loads((d/f'round189-heart-{name}.json').read_text());assert not eventforge.check(ev,walkable=eventforge.map_walkable(ev['map']))
        for ln in eventforge.to_c(ev).splitlines():
            if ln.strip().startswith(('Actor_SetSpeed','Actor_FaceActor','Actor_FaceDirection','Actor_ShowEmote','Actor_SetAnimationAndWait','Event_WaitFrames')):assert ln.strip() in src
    assert 'Actor_WalkToAndWait(ACTOR_TUNNEL_HEART, target, 232);' in src and 'pixel <= 216 ? 240 : 208' in src
    assert 'answer = Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0);' in src

def test_both_answers_clear_transient_portrait_flag():
    body=section('kalay.c','static void Kalay_HeartReturnConfidence(void) {','// A separate optional encounter on reentry.')
    # section() returns the function including or excluding marker depending on helper; normalize.
    if not body.lstrip().startswith('static void'):body='static void Kalay_HeartReturnConfidence(void) {\n'+body
    run_c('''#include <assert.h>
typedef int s32;
enum{SPEAKER_WINDOW_BOTTOM_BAND=0xc000};
enum{ACTOR_TUNNEL_HEART,ACTOR_TUNNEL_GUARD,ACTOR_PARTY_LEADER,FACING_WEST,EMOTE_IN_FRONT=8,EMOTE_WINCE=2,ANIM_NOD,FLAG_DARK_HEART_SPEAKING,FLAG_HEART_CONFIDENCE_KEPT,FLAG_HEART_CONFIDENCE_DECLINED,MsgHeartReturnFear,MsgHeartReturnPlea,MsgHeartReturnTrust,MsgHeartReturnRefuse,MsgHeartReturnGuardLimit};
static int chosen,flag,n,seen[4],closed,nods,kept,declined;
static void Actor_FaceDirection(int a,int d,int f) {assert(a==ACTOR_TUNNEL_HEART&&d==FACING_WEST&&f==8);}
static void Actor_ShowEmote(int a,int d,int f) {assert(a==ACTOR_TUNNEL_HEART&&d==(EMOTE_IN_FRONT|EMOTE_WINCE)&&f==0);}
static void Event_WaitFrames(int f) {assert(f==18);}
static void Actor_FaceActor(int a,int b,int f) {assert(f==8);}
static void Kalay_HeartReturnSay(int m,int a) {assert(!flag);seen[n++]=m;assert(a==(m==MsgHeartReturnGuardLimit?ACTOR_TUNNEL_GUARD:ACTOR_TUNNEL_HEART));}
static void GameFlag_Set(int f) {if(f==FLAG_HEART_CONFIDENCE_KEPT){kept=1;return;}if(f==FLAG_HEART_CONFIDENCE_DECLINED){declined=1;return;}assert(f==FLAG_DARK_HEART_SPEAKING&&!flag);flag=1;}
static void GameFlag_Clear(int f) {if(f==FLAG_HEART_CONFIDENCE_KEPT){kept=0;return;}if(f==FLAG_HEART_CONFIDENCE_DECLINED){declined=0;return;}assert(f==FLAG_DARK_HEART_SPEAKING&&flag);flag=0;}
static void Event_SetMessageId(int m) {assert(flag&&m==MsgHeartReturnPlea);seen[n++]=m;}
static void Event_OpenMessage(int a,int f) {assert(flag&&a==(ACTOR_TUNNEL_HEART|SPEAKER_WINDOW_BOTTOM_BAND));}
static int Event_AskYesNoWithActorAnimation(int a,int f) {assert(flag&&a==ACTOR_PARTY_LEADER);return chosen;}
static void Portrait_CloseWindow(int n) {assert(flag&&n==closed++);}
static void Actor_SetAnimationAndWait(int a,int m) {assert(!flag&&a==ACTOR_TUNNEL_HEART&&m==ANIM_NOD);nods++;}
'''+body+'''\nint main(void){for(chosen=0;chosen<=1;chosen++){flag=n=closed=nods=0;kept=declined=0;Kalay_HeartReturnConfidence();assert(kept==!chosen&&declined==chosen);assert(!flag&&n==4&&closed==2&&nods==!chosen);assert(seen[0]==MsgHeartReturnFear&&seen[1]==MsgHeartReturnPlea&&seen[2]==(chosen?MsgHeartReturnRefuse:MsgHeartReturnTrust)&&seen[3]==MsgHeartReturnGuardLimit);}return 0;}
''')
