import json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='46918b75a4'
TIP='d6d891e608'
from round_source_scope import at
REL='games/tbs/src/scene/survey_excavation_scene.inc'
PO='games/tbs/text/en.po'
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'));import eventforge as ef
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'));import mapfab

def previous(path):
 return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
def scene_body(s):
 return re.search(r'^static void SurveyExcavation_SarahHeartExchange\(void\) \{.*?^}',s,re.M|re.S)[0]
def test_runtime_scope():
 old=previous(REL);new=at(TIP,REL)
 # Comments immediately above the edited function may change; all other source is exact.
 def other(s):return re.sub(r'/// Optional pre-Colosso[^\n]*\n/// [^\n]*\n'+re.escape(scene_body(s)), '',s)
 assert other(old)==other(new)
 assert subprocess.check_output(['git','diff','--name-only',BASE,TIP,'--','games'],cwd=ROOT,text=True).splitlines()==[REL,PO]
 assert at(TIP,PO).startswith(previous(PO))
def test_eventforge_order_and_actor_flags():
 plan=json.loads((ROOT/'tools/ashfall_devkit/scene/plans/round225-sarah-heart.json').read_text());m=mapfab.Source.get('map_editor_kalaysurveyexcavationoriginal')
 assert not ef.check(plan,walkable=lambda x,z:m.cell(0,x//16,z//16)[1:]==(0,0))
 actual=scene_body((ROOT/REL).read_text()); expected=ef.to_c(plan)
 assert re.findall(r'Event_SetMessageId\(([^)]+)\)',actual)==re.findall(r'Event_SetMessageId\(([^)]+)\)',expected)
 assert actual.index('MsgSurveyHeartRecognizesIsaac')<actual.index('MsgSurveyIsaacChallengesHeart')<actual.index('MsgSurveySarahHeartAsk')
 assert 'Event_ShowMessageAndWait(ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0)' in actual
 for flag,count in [('FLAG_DARK_HEART_SPEAKING',4),('FLAG_DARK_SARAH_SPEAKING',4)]:
  assert actual.count(f'GameFlag_Set({flag})')==actual.count(f'GameFlag_Clear({flag})')==count
 assert actual.index('MsgSurveyHeartDismissesIsaac')<actual.index('MsgSurveySarahAddressesIsaac')<actual.index('MsgSurveyIsaacWarnsSarah')<actual.index('MsgSurveySarahHeartAsk')
 assert actual.index('MsgSurveySarahHeartResolve')<actual.index('GameFlag_Set(FLAG_SURVEY_SARAH_HEART_MET)')<actual.index('Event_End()')
def test_text_layout():
 tail=at(TIP,PO)[len(previous(PO)):]
 assert list(map(int,re.findall(r'msgid "(\d+)"',tail)))==[13363,13364,13365,13366,13367]
 assert 'Matthew' not in tail
 for line in re.findall(r'msgstr "([^\n]*)"',tail):
  lines=line.removesuffix('{end_wait}').split(r'\n'); assert len(lines)<=3 and max(map(len,lines))<=27
