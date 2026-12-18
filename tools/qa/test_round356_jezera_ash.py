"""Ash Jenna's contradiction is shown through existing encounter and earned recall."""
import re, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
S=(ROOT/'games/tbs/src/scene/tolbi.c').read_text(); L=(ROOT/'games/tbs/src/scene/lalivero.c').read_text(); P=(ROOT/'games/tbs/text/en.po').read_text()
def fn(s,name):
 return re.search(r'^static\s+\w+\s+'+name+r'\([^;\n]*\)\s*\{.*?^}',s,re.M|re.S)[0]
def old(path):
 return subprocess.check_output(['git','show','0bebaf399d:'+path],cwd=ROOT,text=True)
def test_only_existing_confrontation_with_earned_guard():
 t=fn(S,'Tolbi_JezeraAshAvailable')
 for k in ['FLAG_COLOSSO_OVER','FLAG_DARK_FINALE_DONE','FLAG_MOONLIGHT_ATTACK_SEEN']:
  assert 'GameFlag_Get('+k+')' in t
 for k in ['FLAG_DARK_ASH_JENNA_TOLBI','FLAG_JEZERA_ASH_TOLBI_MET']:
  assert '!GameFlag_Get('+k+')' in t
 t=fn(S,'Tolbi_JezeraAshExchange'); assert 'Tolbi_JezeraAshAvailable()' in t
 assert t.index('MsgJezeraAshIsaac')<t.index('Actor_FaceDirection(ACTOR_PARTY_LEADER, FACING_SOUTH')<t.index('GameFlag_Set(FLAG_JEZERA_ASH_TOLBI_MET)')
 assert 'Event_Start()' not in t and 'Event_End()' not in t
 assert S.count('GameFlag_Set(FLAG_JEZERA_ASH_TOLBI_MET)')==1
 assert fn(S,'Tolbi_MeetAshJenna').replace('  Tolbi_JezeraAshExchange();\n','')==fn(old('games/tbs/src/scene/tolbi.c'),'Tolbi_MeetAshJenna')
 assert fn(S,'Tolbi_JezeraSarahExchange')==fn(old('games/tbs/src/scene/tolbi.c'),'Tolbi_JezeraSarahExchange')
def test_earned_callback_and_original_fallback():
 t=fn(L,'Lalivero_TalkToAshJenna'); branch='''  if (GameFlag_Get(FLAG_JEZERA_ASH_TOLBI_MET)) {
    Event_SetMessageId(MsgJezeraAshRecall);
  } else {
    Event_SetMessageId(MsgDarkLaliveroAshFarewell);
  }'''
 assert branch in t
 assert t.replace(branch,'  Event_SetMessageId(MsgDarkLaliveroAshFarewell);')==fn(old('games/tbs/src/scene/lalivero.c'),'Lalivero_TalkToAshJenna')
def test_layout_and_no_reveal():
 assert P.startswith(old('games/tbs/text/en.po'))
 entries=re.findall(r'msgctxt "MsgJezeraAsh\w+"\nmsgid "(\d+)"\nmsgstr "([^\n]+)"',P)
 assert [int(i) for i,_ in entries]==list(range(13533,13538))
 for _,msg in entries:
  assert not any(w in msg for w in ['Jezera','Masanari','High Empyror','alternate world'])
  lines=msg.replace('{end_wait}','').split('\\n'); assert len(lines)<=3 and all(len(l)<=27 for l in lines)
