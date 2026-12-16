"""Round 260: conditional encounter only, preserve old decoy, wages, and rumor."""
import re, json, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
P='games/tbs/src/scene/kalay_tolbi_docks.c'
S=(ROOT/P).read_text()
BASE='676e08c258'
def function(text,name):
 return re.search(r'^static\s+\w+\s+'+name+r'\([^;\n]*\)\s*\{.*?^}',text,re.M|re.S).group()
def test_unchanged_original_mechanics():
 old=subprocess.check_output(['git','show',BASE+':'+P],cwd=ROOT,text=True)
 for name in ['KalayTolbiDocks_AshLandfallDecoy','KalayTolbiDocks_OfferTraceInquiry','KalayTolbiDocks_OfferWageStatement','KalayTolbiDocks_AjaApproachPending']:
  assert function(old,name)==function(S,name)
def test_only_earned_confrontation_flag():
 f=function(S,'KalayTolbiDocks_AjaAshExchange')
 assert '!GameFlag_Get(FLAG_WEYARD_ASH_DOCKS_DECOY)' in f
 assert 'GameFlag_Get(FLAG_WEYARD_AJA_ASH_DOCKS_MET)' in f
 assert re.findall(r'GameFlag_Set\((FLAG_\w+)\)',f)==['FLAG_DARK_ASH_JENNA_SPEAKING']*3+['FLAG_WEYARD_AJA_ASH_DOCKS_MET']
 assert f.count('GameFlag_Clear(FLAG_DARK_ASH_JENNA_SPEAKING)')==3
 assert f.index('AshWarp_In(')<f.index('MsgAjaAshDockBait')<f.index('MsgAjaAshDockIsaac')<f.index('AshWarp_Out(')<f.index('MsgAjaAshDockMerchant')<f.index('GameFlag_Set(FLAG_WEYARD_AJA_ASH_DOCKS_MET)')
 assert 'Event_Start()' not in f and 'Event_End()' not in f
 assert 'FLAG_WEYARD_AJA_ASH_DOCKS_MET                    0xbb0' in (ROOT/'games/tbs/include/flags.h').read_text()
def test_integration_and_callbacks():
 f=function(S,'KalayTolbiDocks_TalkToAja');assert f.index('KalayTolbiDocks_AjaAshExchange();')<f.index('MsgWeyardAjaDockFinalOrder')<f.index('GameFlag_Set(FLAG_WEYARD_AJA_DOCKS_WITNESSED)')<f.index('KalayTolbiDocks_OfferWageStatement(')
 for name in ['KalayTolbiDocks_TalkToWageMerchant','KalayTolbiDocks_AjaMerchantAfter']:
  f=function(S,name); assert f.index('GameFlag_Get(FLAG_WEYARD_AJA_ASH_DOCKS_MET)')<f.index('MsgAjaAshDockMerchantAfter')<f.index('KalayTolbiDocks_OfferWageStatement(')
def test_dialogue_fit():
 pages=re.findall(r'msgctxt "MsgAjaAshDock\w+"\nmsgid "(\d+)"\nmsgstr "([^\n]+)"',(ROOT/'games/tbs/text/en.po').read_text())
 assert [int(n) for n,_ in pages]==list(range(13459,13467))
 for _,text in pages:
  lines=re.sub(r'\{[^}]+\}','',text).split(r'\n');assert len(lines)<=3 and all(len(line)<=27 for line in lines)
