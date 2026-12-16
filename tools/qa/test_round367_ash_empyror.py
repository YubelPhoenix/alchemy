"""R367 foreknowledge, exact generated continuation, and protected original payoff."""
import re
from round_source_scope import before_round372,at, live_function, function, ROOT
BASE='936574f8bc'; F='FLAG_ASH_EMPYROR_ALTIN_MET'
def test_generated_staging():
 s=live_function('altin.c','Altin_AshEmpyrorExchange');assert '!Altin_ShouldMeetAshHeart()' in s and 'GameFlag_Get('+F+')' in s
 assert s.count('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER')==2
 assert s.rindex('MsgAshEmpyrorAltinAshEnd')<s.index('GameFlag_Set('+F+')')
 assert 'Event_Start()' not in s and 'Event_End()' not in s
 for d in ('east','west','north','south'):
  t=(ROOT/'docs/round367-evidence'/f'{d}-event.c').read_text();t=t[t.index('  FieldCamera_MoveWithinMapBounds'):t.index('  Event_End();')]
  def wrap(m):
   a=m[1].startswith('ACTOR_WEYARD_ASH_ROAD');return ('  GameFlag_Set(FLAG_DARK_ASH_JENNA_SPEAKING);\n' if a else '')+m[0]+'  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n'+('  GameFlag_Clear(FLAG_DARK_ASH_JENNA_SPEAKING);\n' if a else '')
  t=re.sub(r'  Event_ShowMessageAndWait\(([^\n]+)\);\n',wrap,t);assert ''.join('  '+l+'\n' for l in t.splitlines()) in s

def test_heart_departure_precedes_appearance():
 s=live_function('altin.c','Altin_AshHeartExchange');assert s.count('Actor_ReleaseById(ACTOR_WEYARD_HEART_ROAD);\n    Altin_AshEmpyrorExchange();')==2
 p='games/tbs/src/scene/altin.c';old=at(BASE,p);assert s.replace('    Altin_AshEmpyrorExchange();\n','')==function(old,'Altin_AshHeartExchange')
 init=live_function('altin.c','Altin_AshEmpyrorExchange');assert init.index('Actor_SetPosition(ACTOR_WEYARD_EMPYROR_ROAD, PIXELS(472), PIXELS(184))')<init.index('Actor_ConfigureSpriteColor(ACTOR_WEYARD_EMPYROR_ROAD, SPRITE_COLOR_BLACK)')

def test_payoff_preserves_original():
 s=live_function('lamakan_desert.c','LamakanDesert_AshJennaFinale');old=at(BASE,'games/tbs/src/scene/lamakan_desert.c');a=s.index('  if (GameFlag_Get('+F+')) {');b=s.index('  // Isaac recalls',a)
 assert 'MsgAshEmpyrorLamakanRecall' in s[a:b] and 'ACTOR_PARTY_LEADER' in s[a:b]
 assert s.index('MsgWeyardAshIsaacRefuses')<a
 assert s[:a]+s[b:]==function(old,'LamakanDesert_AshJennaFinale')

def test_text_delta_and_forecast():
 p='games/tbs/text/en.po';old=at(BASE,p);cur=before_round372((ROOT/p).read_text())
 def records(t):return {m[1]:m[2] for m in re.finditer(r'msgid "(\d+)"\nmsgstr "([^\n]*)"',t)}
 historical=at('eb9186b30f',p);a,b=records(old),records(historical);assert cur.startswith(historical);assert {i for i in a if a[i]!=b[i]}=={'13567','13568','13574','13594'}
 assert set(b)-set(a)=={str(i) for i in range(13626,13632)}
 assert 'leave Jenna' in a['11494'].lower().replace('jenna','Jenna') or 'Leave Jenna' in a['11494']
 assert 'not leaving her' in a['11495'];assert 'He will refuse.' in b['13626'];assert 'How could she know?' in b['13631']
 for i in [*map(str,range(13626,13632)),'13567','13568','13574','13594']:
  lines=b[i].removesuffix('{end_wait}').split(r'\n');assert len(lines)<=3 and max(map(len,lines))<=27
