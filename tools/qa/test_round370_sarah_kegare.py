"""R370: exact Eventforge body, original transaction and restitution-aware recall."""
import re
from round_source_scope import before_round372,ROOT,at,function,live_function
BASE='7afaeb708d'; TIP='bbf2dabbd4'; F='FLAG_SARAH_KEGARE_ALTIN_MET'
def test_generated_dialogue_and_completion():
 s=live_function('altin.c','Altin_SarahKegareExchange')
 assert '!Altin_ShouldMeetSarah()' in s and 'GameFlag_Get('+F+')' in s
 assert s.count('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER')==8
 assert s.rindex('MsgSarahKegareAltinSarahEnd')<s.index('GameFlag_Set('+F+')')
 assert 'Event_Start()' not in s and 'Event_End()' not in s
 assert s.count('Actor_WalkToAndWait(ACTOR_WEYARD_SARAH_ALTIN, 200, 272)')==4
 historical=function(at(TIP,'games/tbs/src/scene/altin.c'),'Altin_SarahKegareExchange')
 for d in ('east','west','north','south'):
  t=(ROOT/'docs/round370-evidence'/f'{d}-event.c').read_text(); t=t[t.index('  FieldCamera_MoveWithinMapBounds'):t.index('  Event_End();')]
  t=re.sub(r'(  Event_ShowMessageAndWait\((ACTOR_WEYARD_SARAH_ALTIN)[^\n]+;\n)',r'  GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);\n\1  GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);\n',t)
  t=re.sub(r'(  Event_ShowMessageAndWait\([^\n]+;\n)',r'\1  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n',t)
  assert ''.join('  '+l+'\n' for l in t.splitlines()) in historical

def test_original_transaction_and_guards():
 old=at(BASE,'games/tbs/src/scene/altin.c');s=live_function('altin.c','Altin_KegareSupplies')
 assert s.replace('  Altin_SarahKegareExchange();\n','')==function(old,'Altin_KegareSupplies')
 assert s.index('Altin_SarahKegareExchange();')<s.index('MsgWeyardAltinKegareLeave')<s.index('GameFlag_Set(FLAG_WEYARD_KEGARE_ALTIN_SUPPLIES)')
 for name in ['Altin_ShouldMeetSarah','Altin_ShouldMeetKegare','Altin_ReplaceMedicine','Altin_ShopHoldTestimony']:
  assert live_function('altin.c',name)==function(old,name)

def test_recall_outcome():
 s=live_function('altin.c','Altin_SarahRoadExchange');a=s.index('  if (GameFlag_Get('+F+')) {');b=s.index('  Event_SetMessageId(MsgSarahAltinIsaac);',a)
 assert s[:a]+s[b:]==function(at(BASE,'games/tbs/src/scene/altin.c'),'Altin_SarahRoadExchange')
 assert s[a:b].index('GameFlag_Get(FLAG_WEYARD_ALTIN_MEDICINE_REPLACED)')<s[a:b].index('MsgSarahKegareAltinReplaced')<s[a:b].index('} else {')<s[a:b].index('MsgSarahKegareAltinNotYet')
 assert 'PartyInventory_' not in s[a:b] and 'FLAG_WEYARD_ALTIN_MEDICINE_REPLACED);' not in s[a:b]

def test_append_only():
 p='games/tbs/text/en.po';old=at(BASE,p);new=at(TIP,p);assert new.startswith(old) and before_round372((ROOT/p).read_text()).startswith(new)
 assert re.findall(r'msgid "(\d+)"',new[len(old):])==list(map(str,range(13651,13662)))
 for line in re.findall(r'msgstr "([^\n]*)"',new[len(old):]):
  x=line.removesuffix('{end_wait}').split(r'\n');assert len(x)<=3 and max(map(len,x))<=27
 p='games/tbs/include/flags.h';assert (ROOT/p).read_text().startswith(at(BASE,p));assert (ROOT/p).read_text().count('#define '+F+' 0xbcc')==1
