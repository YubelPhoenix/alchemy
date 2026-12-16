"""Round236 optional Xian exchange: scoped agency, choreography and unchanged quest gates."""
import json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='3627b08509'
X='games/tbs/src/scene/xian.c'; P='games/tbs/text/en.po'
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/ashfall_devkit/runner')]
import eventforge as ef
import pathing

def live(p):return (ROOT/p).read_text()
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def parts(s):
    a=s.index('/// Optional, after the silk bargain'); b=s.index('static void Xian_TalkToReliefKegare',a)
    return s[:a],s[a:b],s[b:]

def test_owned_scope_and_gates():
    a,b,c=parts(live(X)); x,y,z=parts(old(X)); assert (a,c)==(x,z)
    guard=lambda s: s[s.index('  if (!Xian_AjaAvailable()'):s.index('  FieldCamera_MoveWithinMapBounds')]
    assert guard(b)==guard(y)
    assert 'GameFlag_Set' not in b and 'Actor_SetPosition' not in b
    assert c.index('Xian_AjaReliefExchange();') < c.index('GameFlag_Set(FLAG_WEYARD_KEGARE_XIAN_RELIEF);')
    assert re.findall(r'Actor_WalkToAndWait\(ACTOR_WEYARD_AJA,[^\n]+',b)==re.findall(r'Actor_WalkToAndWait\(ACTOR_WEYARD_AJA,[^\n]+',y)

def test_append_only_dialogue():
    s=live(P); prev=old(P); assert s.startswith(prev)
    added=s[len(prev):]; assert re.findall(r'msgid "(\d+)"',added)==['13394','13395']
    for t in re.findall(r'msgstr "([^\n]*)"',added):
        lines=t.removesuffix('{end_wait}').split(r'\n'); assert len(lines)<=3 and max(map(len,lines))<=27

def test_eventforge_and_actor_routes():
    p=json.loads(live('tools/ashfall_devkit/scene/plans/round236-aja-kegare.json'))
    assert not ef.check(p,walkable=ef.map_walkable(p['map']))
    b=parts(live(X))[1]
    assert re.findall(r'Event_SetMessageId\(([^)]+)\)',b)==re.findall(r'Event_SetMessageId\(([^)]+)\)',ef.to_c(p))
    assert [s['say'] for s in p['beats'] if 'say' in s]==['ACTOR_WEYARD_AJA','ACTOR_WEYARD_KEGARE','ACTOR_WEYARD_AJA','ACTOR_PARTY_LEADER','ACTOR_WEYARD_AJA','ACTOR_WEYARD_KEGARE','ACTOR_WEYARD_AJA']
    last=(280,408)
    for beat in p['beats']:
        if beat.get('walk')!='ACTOR_PARTY_LEADER':continue
        to=tuple(beat['to']); pts,_=pathing.route(p['map'],last,to,avoid=[(280,392),(261,408),(312,392)])
        assert pts==[to]; last=to
    assert last==(280,408)
