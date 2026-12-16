"""Preserve all source and message IDs outside the optional Kegare dialogue revision."""
import re, subprocess
from test_pass295_continuity import ROOT
BASE='92f43cf17dc8e1a688f4f5a6e88410a14d5f9ecf'
TEXT='games/tbs/text/en.po'
KEYS={'MsgDarkKegareIsaacReady','MsgDarkKegareMiaResolves','MsgDarkKegareBeaten','MsgDarkKegareMiaAfter','MsgDarkKegareSelf','MsgDarkKegareMiaChance','MsgDarkKegareEnvy','MsgDarkKegareMiaReflects'}
def read_base(p):
 return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def test_only_eight_existing_messages_changed():
 old=read_base(TEXT);new=(ROOT/TEXT).read_text()
 def blocks(s):return {m[1]:m[0] for m in re.finditer(r'msgctxt "([^\n"]+)"\nmsgid "\d+"\nmsgstr [\s\S]*?(?=\n\nmsgctxt|\Z)',s) if m[1] in KEYS}
 a,b=blocks(old),blocks(new);assert set(a)==set(b)==KEYS
 for k in KEYS:
  assert a[k]!=b[k]
  assert a[k].split('msgstr ')[0]==b[k].split('msgstr ')[0]
  text=b[k].split('msgstr "')[1].removesuffix('"').removesuffix('{end_wait}')
  for page in text.split('{page_break}'):
   assert len(page.split(r'\n'))<=3 and all(len(line)<=27 for line in page.split(r'\n'))
  new=new.replace(b[k],a[k],1)
 assert new==old

def test_farewell_event_and_conditional_name_handoff_unchanged():
 p='games/tbs/src/scene/lalivero.c';assert (ROOT/p).read_text()==read_base(p)
 t=(ROOT/TEXT).read_text();assert 'You chose to hurt us.' in t and 'If she seals your Psynergy,' in t
