"""R371: generated exchange, guarded one-shot, independent Venus callback."""
import re
from round_source_scope import before_round372,ROOT,at,function,live_function
BASE='bbf2dabbd4';F='FLAG_SARAH_EMPYROR_TOLBI_MET'
def test_generated_dialogue_and_completion():
 s=live_function('tolbi.c','Tolbi_SarahEmpyrorExchange')
 assert '!Tolbi_SarahEmpyrorAvailable()' in s and s.count('GameFlag_Set('+F+')')==1
 assert s.count('Event_ShowMessageAndWait(ACTOR_PARTY_LEADER')==8
 assert s.rindex('MsgSarahEmpyrorSarahEnd')<s.index('Actor_ReleaseById(ACTOR_TOLBI_EMPYROR)')<s.index('GameFlag_Set('+F+')')
 for d in ('east','west','north','south'):
  t=(ROOT/'docs/round390-evidence'/f'{d}-event.c').read_text(); t=t[t.index('  FieldCamera_MoveWithinMapBounds'):t.index('  Event_End();')].replace('  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);\n','')
  t=re.sub(r'(  Event_ShowMessageAndWait\((ACTOR_TOLBI_SARAH)[^\n]+;\n)',r'  GameFlag_Set(FLAG_DARK_SARAH_SPEAKING);\n\1  GameFlag_Clear(FLAG_DARK_SARAH_SPEAKING);\n',t)
  t=re.sub(r'(  Event_ShowMessageAndWait\([^\n]+;\n)',r'\1  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n',t)
  assert ''.join('  '+l+'\n' for l in t.splitlines()) in s

def test_original_talk_and_gates():
 s=live_function('tolbi.c','Tolbi_SarahEmpyrorAvailable');old=at(BASE,'games/tbs/src/scene/tolbi.c')
 for f in ['FLAG_COLOSSO_OVER','FLAG_BABI_SPOKE_AFTER_COLOSSO','FLAG_WEYARD_SARAH_VAULT_MET']:
  assert 'GameFlag_Get('+f+')' in s
 for f in ['FLAG_DARK_SARAH_TOLBI_FOUGHT','FLAG_VENUS_LIGHTHOUSE_LIT','FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED',F]:
  assert '!GameFlag_Get('+f+')' in s
 for fn in ['Tolbi_SarahAjaAvailable','Tolbi_JezeraSarahAvailable','Tolbi_JezeraAshAvailable']:
  assert '!'+fn+'()' in s
  assert live_function('tolbi.c',fn)==function(old,fn)
 assert live_function('tolbi.c','Tolbi_TalkToSarah')==function(old,'Tolbi_TalkToSarah')

def test_recall_is_part_of_first_venus_report():
 s=live_function('lalivero.c','Lalivero_TalkToSarah');a=s.index('    if (GameFlag_Get('+F+')) {');b=s.index('    if (GameFlag_Get(FLAG_WEYARD_SHEBA_REQUEST_SHARED))',a)
 assert s[:a]+s[b:]==function(at(BASE,'games/tbs/src/scene/lalivero.c'),'Lalivero_TalkToSarah')
 assert s.index('if (GameFlag_Get(FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED)')<s.index('MsgWeyardSarahFelixReply')<a<b<s.index('GameFlag_Set(FLAG_WEYARD_SARAH_VENUS_FALL_SHARED)')
 assert 'MsgSarahEmpyrorRecallIsaac' in s[a:b] and 'MsgSarahEmpyrorRecallSarah' in s[a:b]

def test_append_only():
 p='games/tbs/text/en.po';old=at(BASE,p);new=before_round372((ROOT/p).read_text());assert new.startswith(old)
 assert re.findall(r'msgid "(\d+)"',new[len(old):])==list(map(str,range(13662,13672)))
 for line in re.findall(r'msgstr "([^\n]*)"',new[len(old):]):
  x=line.removesuffix('{end_wait}').split(r'\n');assert len(x)<=3 and max(map(len,x))<=27
 p='games/tbs/include/flags.h';assert (ROOT/p).read_text().startswith(at(BASE,p));assert (ROOT/p).read_text().count('#define '+F+' 0xbcd')==1
