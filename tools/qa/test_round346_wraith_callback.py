"""Keep the optional spoken recognition distinct from first contact."""
from test_pass295_continuity import ROOT
from round_anchor import anchored
import subprocess

@anchored('38624cb42a352824dafb697fda44d04a767ff1d3')
def test_exact_dialogue_scope_and_callback():
    p='games/tbs/text/en.po'
    old=subprocess.check_output(['git','show','689a440b52:'+p],cwd=ROOT,text=True)
    before='msgctxt "MsgRiftWraithRitualIvan"\nmsgid "13147"\nmsgstr "How do you know my name?{end_wait}"'
    after='msgctxt "MsgRiftWraithRitualIvan"\nmsgid "13147"\nmsgstr "You knew my name before.\\nHave we met somewhere?{end_wait}"'
    assert old.count(before)==1
    assert (ROOT/p).read_text()==old.replace(before,after)
    assert all(len(s)<=27 for s in ['You knew my name before.','Have we met somewhere?'])
    scene='games/tbs/src/scene/umbral_rift.c'
    assert (ROOT/scene).read_text()==subprocess.check_output(['git','show','689a440b52:'+scene],cwd=ROOT,text=True)
