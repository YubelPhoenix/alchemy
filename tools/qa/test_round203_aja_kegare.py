"""Round203 inter-character exchange: exact owned scope and generated stage."""
import json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='6dcb4b8b8364263194a0a5b23edba2598e742dac'
X='games/tbs/src/scene/xian.c'; P='games/tbs/text/en.po'
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/ashfall_devkit/runner')]
import eventforge as ef
import pathing
from round_anchor import anchored

def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def live(p):return (ROOT/p).read_text()
def extract(s,a,b):return s[s.index(a):s.index(b,s.index(a))]

@anchored("3738a7da50")
def test_scope():
    s=live(X);block=extract(s,'/// Optional, after the silk bargain','static void Xian_TalkToReliefKegare')
    assert s.replace(block,'',1).replace('    Xian_AjaReliefExchange();\n','',1)==old(X)
    t=live(P);assert t.startswith(old(P));added=t[len(old(P)):]
    assert [int(x) for x in re.findall(r'msgid "(\d+)"',added)]==list(range(13260,13265))
    for v in re.findall(r'msgstr "([^\n]*)"',added):
        lines=v.removesuffix('{end_wait}').split(r'\n');assert len(lines)<=3 and max(map(len,lines))<=27
    assert 'GameFlag_Set' not in block and 'Actor_SetPosition' not in block
    assert 'FLAG_WEYARD_AJA_XIAN_BARGAIN' in block and 'Xian_AjaAvailable()' in block
    assert s.index('    Xian_AjaReliefExchange();')<s.index('    GameFlag_Set(FLAG_WEYARD_KEGARE_XIAN_RELIEF);')

@anchored("3738a7da50")
def test_eventforge_and_route():
    ev=json.loads(live('tools/ashfall_devkit/scene/plans/round203-aja-kegare.json'))
    assert not ef.check(ev,walkable=ef.map_walkable(ev['map']))
    block=extract(live(X),'static void Xian_AjaReliefExchange(void) {','static void Xian_TalkToReliefKegare')
    assert re.findall(r'Event_SetMessageId\(([^)]+)\)',block)==re.findall(r'Event_SetMessageId\(([^)]+)\)',ef.to_c(ev))
    assert all(b.get('say')!='ACTOR_PARTY_LEADER' for b in ev['beats'])
    route=[tuple(b['to']) for b in ev['beats'] if 'walk' in b]; assert route[-1]==(392,304) and (312,392) in route
    last=(392,304)
    for to in route:
        pts,_=pathing.route(ev['map'],last,to,avoid=[(280,392),(280,408),(261,408),(420,304),(300,416)])
        assert pts==[to],(last,to,pts)
        last=to
