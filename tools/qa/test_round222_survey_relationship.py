"""Round222: optional Survey testimony and Sarah/Heart relationship guard."""
import itertools,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
BASE='bea7be45f767c934502d82e7e1992ee5d04eecdc'
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/scene'));import eventforge as ef
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'));import mapfab
REL='games/tbs/src/scene/survey_excavation_scene.inc'
CHECKPOINT='d1df95cc624200af426fc5b16419ea790ba3b0a3'
S=subprocess.check_output(['git','show',CHECKPOINT+':'+REL],cwd=ROOT,text=True)
def test_gate_and_completion():
 block=S.split('static s32 SurveyExcavation_SarahHeartAvailable(void) {')[1].split('}',1)[0]
 names=re.findall(r'GameFlag_Get\((FLAG_\w+)\)',block);assert len(names)==9
 expr=block.split('return ',1)[1].split(';',1)[0].replace('&&',' and ').replace('!',' not ').replace('\n',' ')
 for bits in itertools.product((False,True),repeat=9):
  vals=dict(zip(names,bits));py=re.sub(r'GameFlag_Get\((FLAG_\w+)\)',lambda m:str(vals[m[1]]),expr)
  assert bool(eval(py))==bool(all(bits[:5]) and not any(bits[5:]))
 fn=S.split('static void SurveyExcavation_SarahHeartExchange(void) {')[1].split('\n}',1)[0]
 assert fn.index('SurveyExcavation_SarahHeartAvailable()')<fn.index('Event_Start()')<fn.index('GameFlag_Set(FLAG_SURVEY_SARAH_HEART_MET)')<fn.index('Event_End()')
 assert fn.count('GameFlag_Set(FLAG_DARK_SARAH_SPEAKING)')==fn.count('GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING)')==3
 assert fn.count('GameFlag_Set(FLAG_DARK_HEART_SPEAKING)')==fn.count('GameFlag_Clear(FLAG_DARK_HEART_SPEAKING)')==2

def test_eventforge_and_static_departure():
 s=mapfab.Source.get('map_editor_kalaysurveyexcavationoriginal')
 def walkable(x,z):return s.cell(0,x//16,z//16)[1:]==(0,0)
 for name in ['round222-survey-witness','round222-sarah-heart']:
  ev=json.loads((ROOT/'tools/ashfall_devkit/scene/plans'/f'{name}.json').read_text()); assert not ef.check(ev,walkable=walkable)
  assert all(m in S for m in re.findall(r'Event_SetMessageId\(([^)]+)\)',ef.to_c(ev)))
 assert all(walkable(x,328) for x in range(280,345))
 assert all(walkable(280,z) for z in range(328,361))
 assert all(walkable(x,360) for x in range(232,281))
 assert walkable(376,328) and walkable(344,328)

def test_existing_map_unchanged():
 assert not subprocess.check_output(['git','diff',BASE,'--','games/tbs/src/map/map_editor_kalaysurveyexcavationoriginal'],cwd=ROOT)

def test_text_append_only_and_layout():
 rel='games/tbs/text/en.po';old=subprocess.check_output(['git','show',BASE+':'+rel],cwd=ROOT,text=True);new=subprocess.check_output(['git','show',CHECKPOINT+':'+rel],cwd=ROOT,text=True); assert new.startswith(old)
 tail=new[len(old):];assert list(map(int,re.findall(r'msgid "(\d+)"',tail)))==list(range(13356,13363))
 for value in re.findall(r'msgstr "([^\n]*)"',tail):
  for page in value.removesuffix('{end_wait}').split('{page_break}'):
   lines=page.split(r'\n'); assert len(lines)<=3 and max(map(len,lines))<=27

def test_witness_gate_and_reward():
 fn=S.split('static void SurveyExcavation_TalkWorker(void) {')[1].split('static s32 SurveyExcavation_SarahHeartAvailable',1)[0]
 assert fn.index('FLAG_SURVEY_GUARDIAN_REPORTED')<fn.index('SurveyExcavation_WitnessExchange()')<fn.index('Party_AdjustCoins(40)')
 assert all(f in fn[:fn.index('SurveyExcavation_WitnessExchange()')] for f in ['FLAG_SURVEY_CREW_TOOLS_RETURNED','FLAG_WEYARD_SURVEY_CHANNEL_COMPARED','FLAG_WEYARD_TUNNEL_SURVEY','FLAG_WEYARD_HEART_RETURN'])
