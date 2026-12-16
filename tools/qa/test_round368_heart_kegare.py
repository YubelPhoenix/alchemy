"""R368 continuation, witness payoff and preservation of old encounters."""
import re
from round_source_scope import before_round372,at, live_function, function, ROOT
BASE='eb9186b30f'; F='FLAG_HEART_KEGARE_SUHALLA_MET'
def test_generated_staging():
 s=live_function('suhalla.c','Suhalla_HeartKegareExchange')
 assert '!Suhalla_KegareRoadAvailable()' in s and 'GameFlag_Get('+F+')' in s
 assert s.count('MsgHeartKegareSuhallaIdentify')==2
 assert s.index('MsgHeartKegareSuhallaIdentify')<s.index('MsgHeartKegareSuhallaChoice')
 assert s.rindex('MsgHeartKegareSuhallaEnd')<s.index('GameFlag_Set('+F+')')
 assert 'Event_Start()' not in s and 'Event_End()' not in s and 'Actor_ReleaseById' not in s
 assert s.count('Actor_WalkToAndWait(ACTOR_WEYARD_KEGARE, 216, 184)')==2
 for d in ('east','west','north','south'):
  t=(ROOT/'docs/round368-evidence'/f'{d}-event.c').read_text();t=t[t.index('  FieldCamera_MoveWithinMapBounds'):t.index('  Event_End();')]
  def wrap(m):
   a=m[1].startswith('ACTOR_WEYARD_HEART');return ('  GameFlag_Set(FLAG_DARK_HEART_SPEAKING);\n' if a else '')+m[0]+'  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n'+('  GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);\n' if a else '')
  t=re.sub(r'  Event_ShowMessageAndWait\(([^\n]+)\);\n',wrap,t);assert ''.join('  '+l+'\n' for l in t.splitlines()) in s

def test_original_independent_routes():
 p='games/tbs/src/scene/suhalla.c';old=at(BASE,p)
 s=live_function('suhalla.c','Suhalla_AjaHeartExchange');assert s.replace('  Suhalla_HeartKegareExchange();\n','')==function(old,'Suhalla_AjaHeartExchange')
 assert s.index('  Suhalla_HeartKegareExchange();')<s.index('  Actor_ReleaseById(ACTOR_WEYARD_HEART);')
 assert s.rindex('Actor_WalkToAndWait(ACTOR_WEYARD_AJA, 152, 248)')<s.index('  Suhalla_HeartKegareExchange();')
 for name in ['Suhalla_KegareRoadExchange','Suhalla_KegareRoadAvailable','Suhalla_AjaHeartEligible']:
  assert live_function('suhalla.c',name)==function(old,name)

def test_callback_preserves_battle():
 p='games/tbs/src/scene/suhalla_desert.c';old=at(BASE,p);s=function(at('975cd858ff',p),'SuhallaDesert_TalkToHeart');a=s.index('  if (GameFlag_Get('+F+')) {');b=s.index('  if (GameFlag_Get(FLAG_AJA_HEART_SUHALLA_MET))',a)
 assert s[:a]+s[b:]==function(old,'SuhallaDesert_TalkToHeart')
 assert s[a:b].replace('SuhallaDesert_HeartSays();','SuhallaDesert_HeartSays(SPEAKER_WINDOW_BOTTOM_BAND);').replace('ACTOR_PARTY_LEADER, 0, 2','ACTOR_PARTY_LEADER | SPEAKER_WINDOW_BOTTOM_BAND, 0, 2') in live_function('suhalla_desert.c','SuhallaDesert_TalkToHeart')
 assert 'MsgHeartKegareDesertRecall' in s[a:b] and 'ACTOR_PARTY_LEADER' in s[a:b] and 'SuhallaDesert_HeartSays();' in s[a:b]

def test_append_only():
 p='games/tbs/text/en.po';old=at(BASE,p);new=at('975cd858ff',p);assert new.startswith(old);assert before_round372((ROOT/p).read_text()).startswith(new)
 ids=re.findall(r'msgid "(\d+)"',new[len(old):]);assert ids==list(map(str,range(13632,13642)))
 for line in re.findall(r'msgstr "([^\n]*)"',new[len(old):]):
  x=line.removesuffix('{end_wait}').split(r'\n');assert len(x)<=3 and max(map(len,x))<=27
 p='games/tbs/include/flags.h';assert (ROOT/p).read_text().startswith(at(BASE,p));assert (ROOT/p).read_text().count('#define '+F+' 0xbca')==1
