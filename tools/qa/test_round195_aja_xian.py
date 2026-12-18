"""Optional midgame Aja: generated choreography, availability and earned-only continuity."""
from pathlib import Path
import json, re, subprocess, sys
from test_pass295_continuity import ROOT, run_c
BASE='3de9782827c60e0ba731a65b7a0c36134c11e2ed'
X='games/tbs/src/scene/xian.c'; T='games/tbs/src/scene/kalay_tolbi_docks.c'
P='games/tbs/text/en.po'; F='games/tbs/include/flags.h'
flag='FLAG_WEYARD_AJA_XIAN_BARGAIN'
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/qa/collision')]
import eventforge as ef
import core

def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def live(p):return (ROOT/p).read_text()
def extract(s,a,b):return s[s.index(a):s.index(b,s.index(a))]

def test_scope():
    # Historical Round195 scope is pinned; later independent optional encounters have their own guard.
    def live(p):
        return subprocess.check_output(["git", "show", "965c5554dd6f5ee47c54c5e46619e9ac252501c3:"+p],cwd=ROOT,text=True)
    s=live(X);a=old(X)
    # Reverse only the new optional actor registration, condition, event and triggers.
    s=s.replace('  ACTOR_WEYARD_RELIEF_CRATES,\n  ACTOR_WEYARD_AJA\n','  ACTOR_WEYARD_RELIEF_CRATES\n',1)
    s=s.replace(extract(s,'// Independent, optional pre-Altin presence','const struct ActorTemplate *Xian_GetActorTemplates'),'',1)
    s=s.replace(extract(s,'  gXian_ActorTemplates[ACTOR_WEYARD_AJA','  gXian_ActorTemplates[ACTOR_WEYARD_KEGARE'),'',1)
    s=s.replace(extract(s,'    { SPRITE_ALDERWATCH_AJA, FLAG_WEYARD_AJA_XIAN_BARGAIN','    { SCENE_TABLE_END },'),'',1)
    s=s.replace(extract(s,'/// Optional pre-Altin bargain:', 'struct Trigger gXian_Triggers[]'),'',1)
    s=s.replace(extract(s,'    { TRIGGER_TALK, ACTOR_WEYARD_AJA, FLAG_WEYARD_AJA_XIAN_BARGAIN','    { STEP_TRIGGER_WALKING_INTO(FACING_NORTH), 1,'),'',1)
    assert s==a
    s=live(T); block=extract(s,'  if (GameFlag_Get(FLAG_WEYARD_AJA_XIAN_BARGAIN)) {','  Actor_FaceActor(ACTOR_DOCKS_AJA, ACTOR_DOCKS_MERCHANT, 0);')
    assert 'MsgAjaTolbiXianEchoIsaac' in block and 'MsgAjaTolbiXianEchoAja' in block
    assert s.replace(block,'',1)==old(T)
    assert live(F).replace('\n/* Round195: witnessed optional Xian silk bargain. */\n#define '+flag+' 0xb91\n','',1)==old(F)
    assert live(P).startswith(old(P))
    adds=live(P)[len(old(P)):]
    assert [int(x) for x in re.findall(r'msgid "(\d+)"',adds)]==list(range(13249,13260))
    for t in re.findall(r'msgstr "([^\n]*)"',adds):
        lines=t.removesuffix('{end_wait}').split(r'\n'); assert len(lines)<=3 and max(map(len,lines))<=27
        assert not any(w in t for w in ('Masanari','Yatagarasu','Empyror'))
    assert json.loads(live('tools/ashfall_qa/flag_registry.json'))['allocations']['0xb91']['name']==flag

def test_availability_exhaustive():
    # Stop at this function's own closing brace, not later-added neighbors.
    source=extract(live(X),'static s32 Xian_AjaAvailable(void) {','\n}\n')+'\n}'
    names=list(dict.fromkeys(re.findall(r'FLAG_\w+',source)));assert len(names)==5
    run_c('''#include <assert.h>\ntypedef int s32;\n'''+ 'enum{'+','.join(names)+'};\n'+'''
static int mask;
static int GameFlag_Get(int id){return (mask>>id)&1;}
'''+source+'''
int main(void){for(mask=0;mask<32;mask++)assert(!!Xian_AjaAvailable()==(mask==3));return 0;}
''')

def test_generated_event_and_safe_stages():
    source=extract(live(X),'static void Xian_AjaSilkBargain(void) {','\n}\n')+'\n}'
    plan=ROOT/'tools/ashfall_devkit/scene/plans/round195-aja-xian.json';j=json.loads(plan.read_text())
    assert not ef.check(j,walkable=ef.map_walkable(j['map']))
    # Each generated action is present in order (speaker framing is a local native adaptation).
    generated=ef.to_c(j);seq=re.findall(r'Event_SetMessageId\(([^)]+)\)',generated)
    assert re.findall(r'Event_SetMessageId\(([^)]+)\)',source)==seq
    assert source.index('MsgAjaXianAgreement')<source.index('GameFlag_Set('+flag+')')<source.index('Event_End()')
    assert source.index('!Actor_GetById(ACTOR_MAN_ON_KINU)')<source.index('Event_Start()')
    m=core.Map(ROOT,'Field_Map072')
    for direction in ('north','south'):
        plan=json.loads((ROOT/f'tools/ashfall_devkit/scene/plans/round195-aja-stage-{direction}.json').read_text())
        assert not ef.check(plan,walkable=ef.map_walkable(plan['map']))
        for b in plan['beats']:
            x,z=b['to']; c=m.cell(*m.actor_cell(x,z));assert c['behavior']==0 and c['shape_def']==(0,0,0,0)
            assert f'Actor_WalkToAndWait(ACTOR_PARTY_LEADER, {x}, {z});' in source
    # New callback cannot replay the first event or replace Kegare's relief flags.
    assert f'{{ TRIGGER_TALK, ACTOR_WEYARD_AJA, {flag}, EVENT(Xian_AjaSilkBargain) }}' in live(X)
    assert f'IF_FLAG_SET({flag}), MSGNO(MsgAjaXianRepeat)' in live(X)
