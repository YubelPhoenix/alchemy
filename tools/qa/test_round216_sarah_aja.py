"""Round216 isolated optional Tolbi encounter guards, native route and text."""
import itertools,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='426cd89199711667988cd8c39acdb956b7bb0eb4'
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'));import eventforge as ef
sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'));import viewer,terrain
X='games/tbs/src/scene/tolbi.c'; H='games/tbs/src/scene/tolbi.h'; P='games/tbs/text/en.po'
def live(p):return (ROOT/p).read_text()
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def block():
 s=live(X);return s[s.index('/// Optional encounter when Sarah'):s.index('static void Tolbi_TalkToSarah(void)')]
def test_runtime_scope():
 s=live(X);g=s[s.index('static s32 Tolbi_SarahAjaAvailable(void)'):s.index('/// Growth on the sprout')]
 s=s.replace(g,'const struct ActorTemplate *Tolbi_GetActorTemplates(void) {\n  return gTolbiActorTemplates;\n}\n\n').replace(block(),'').replace('  Tolbi_SarahAjaExchange();\n','')
 s=s.replace('    { SPRITE_ALDERWATCH_AJA, IF_FLAG_SET(FLAG_WEYARD_SARAH_LIST_VERIFIED), MOVEMENT_TYPE_STAND,\n        PIXELS(264), 0, PIXELS(296), FACING_WEST, TALK_FACING_KEEP, 0 },\n','').replace('    { TRIGGER_TALK, ACTOR_TOLBI_AJA, CONDITION_ALWAYS, EVENT(Tolbi_TalkToSarah) },\n','')
 assert s==old(X)
 assert live(H).replace('  ACTOR_TOLBI_AJA = 36,\n','')==old(H)
def test_eligibility_all_combinations():
 s=live(X);fn=s[s.index('static s32 Tolbi_SarahAjaAvailable(void)'):s.index('const struct ActorTemplate *Tolbi_GetActorTemplates(void)')]
 names=re.findall(r'GameFlag_Get\((FLAG_\w+)\)',fn)
 assert names==['FLAG_WEYARD_AJA_DOCKS_WITNESSED','FLAG_WEYARD_SARAH_LIST_REQUEST','FLAG_WEYARD_SARAH_LIST_VERIFIED','FLAG_WEYARD_SARAH_LIST_CLOSED','FLAG_DARK_SARAH_TOLBI_FOUGHT','FLAG_COLOSSO_OVER']
 expr=fn.split('return ',1)[1].split(';',1)[0].replace('&&',' and ').replace('!',' not ').replace('\n',' ')
 for bits in itertools.product((False,True),repeat=6):
  vals=dict(zip(names,bits));py=re.sub(r'GameFlag_Get\((FLAG_\w+)\)',lambda m:str(vals[m[1]]),expr)
  assert bool(eval(py))==bool(all(bits[:3]) and not any(bits[3:]))
def test_eventforge_native_route():
 ev=json.loads(live('tools/ashfall_devkit/scene/plans/round216-sarah-aja.json'));p=viewer.Project(str(ROOT));d=p.load(next(i for i,row in enumerate(p.rows) if row[0]=='Field_Map119'))
 def walkable(x,z):
  i=terrain.cell_index(d,0,x,z);c=d['cells'][i];return c[1]==0 and d['shapes'][c[2]][0]&15 in (0,14,15)
 assert not ef.check(ev,walkable=walkable)
 assert all(walkable(264,z) for z in range(296,441))
 assert re.findall(r'Event_SetMessageId\(([^)]+)\)',block())==re.findall(r'Event_SetMessageId\(([^)]+)\)',ef.to_c(ev))
 assert block().count('GameFlag_Set(FLAG_DARK_SARAH_SPEAKING)')==block().count('GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING)')==3
 assert 'Actor_SetPosition(ACTOR_TOLBI_AJA, PIXELS(-64), PIXELS(-64))' in block()
def test_append_only_text():
 t=live(P);assert t.startswith(old(P));t=t[len(old(P)):]
 assert list(map(int,re.findall(r'msgid "(\d+)"',t)))==list(range(13289,13294))
 for v in re.findall(r'msgstr "([^\n]*)"',t):
  ls=v.removesuffix('{end_wait}').split(r'\n');assert len(ls)<=3 and max(map(len,ls))<=27
