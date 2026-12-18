import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; BASE='0cfb5efffc9c8ad85da2defeb942c14f11f07cd7'
X='games/tbs/src/scene/lalivero.c'; P='games/tbs/text/en.po'
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'));import eventforge as ef

def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def live(p):return (ROOT/p).read_text()
def block():
 s=live(X);return s[s.index('/// Optional pre-farewell exchange'):s.index('static void Lalivero_TalkToAshJenna(void)')]

def test_scope():
 assert live(X).replace(block(),'').replace('  Lalivero_SarahAshExchange();\n','')==old(X)
 t=live(P);assert t.startswith(old(P));t=t[len(old(P)):]
 assert list(map(int,re.findall(r'msgid "(\d+)"',t)))==list(range(13284,13289))
 for v in re.findall(r'msgstr "([^\n]*)"',t):
  ls=v.removesuffix('{end_wait}').split(r'\n'); assert len(ls)<=3 and max(map(len,ls))<=27

def test_guard_and_transient_state():
 b=block();assert 'FLAG_DARK_SARAH_LALIVERO_FOUGHT' in b and 'FLAG_DARK_ASH_JENNA_TOLBI' in b
 assert b.index('return;')<b.index('FieldCamera_MoveWithinMapBounds')
 assert b.count('GameFlag_Set(FLAG_DARK_SARAH_SPEAKING)')==b.count('GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING)')==3
 assert 'Actor_SetPosition' not in b and 'FieldCamera_FollowActor(ACTOR_PARTY_LEADER' in b

def test_generated_dialogue_order():
 ev=json.loads(live('tools/ashfall_devkit/scene/plans/round212-sarah-ash.json')); assert not ef.check(ev)
 assert re.findall(r'Event_SetMessageId\(([^)]+)\)',block())==re.findall(r'Event_SetMessageId\(([^)]+)\)',ef.to_c(ev))
 assert [b['say'] for b in ev['beats'] if 'say' in b]==['ACTOR_LALIVERO_SARAH','ACTOR_LALIVERO_ASH_JENNA','ACTOR_LALIVERO_SARAH','ACTOR_LALIVERO_ASH_JENNA','ACTOR_LALIVERO_SARAH']
