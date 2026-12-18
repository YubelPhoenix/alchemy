"""R364 exact-source checks for the optional Suhalla relationship."""
import re,subprocess
from test_pass295_continuity import ROOT,SC,section,run_c
from round_source_scope import catalogue_delta
TIP="1f44cc33e6"
BASE='554d6c0dec'
FLAG='FLAG_AJA_HEART_SUHALLA_MET'
def old(p): return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def test_gate():
 g=section('suhalla.c','static s32 Suhalla_AjaHeartEligible(void)','static void Suhalla_PlaceHeart');names=list(dict.fromkeys(re.findall(r'GameFlag_Get\((FLAG_\w+)\)',g)));req=['FLAG_BABI_SPOKE_AFTER_COLOSSO','FLAG_COLOSSO_OVER','FLAG_WEYARD_PAIR_EARLY'];forbid=['FLAG_SUHALLA_GATE_ATTACK_SEEN','FLAG_LALIVERO_WOUNDED_SOLDIERS_SEEN','FLAG_DARK_HEART_MET','FLAG_DARK_HEART_FOUGHT','FLAG_DARK_HEART_BEATEN','FLAG_DARK_RIFT_BEATEN',FLAG];expected=' && '.join(['GameFlag_Get('+f+')' for f in req]+['!GameFlag_Get('+f+')' for f in forbid]);run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(names)+'};\nstatic int bits;\nstatic int GameFlag_Get(int f){return (bits>>f)&1;}\n'+g+'\nint main(void){for(bits=0;bits<'+str(1<<len(names))+';bits++)assert(!!Suhalla_AjaHeartEligible()==!!('+expected+'));return 0;}')
def test_scene():
 s=(SC/'suhalla.c').read_text();g=section('suhalla.c','static void Suhalla_AjaHeartExchange(void)','/// A woman asks whether');assert g.count('MsgAjaHeartIsaac')==3;assert g.count('MsgAjaHeartResolve')==3;assert g.rindex('MsgAjaHeartResolve')<g.index('GameFlag_Set('+FLAG+')');assert 'Suhalla_PlaceHeart();' in s;assert 'Actor_ReleaseById(ACTOR_WEYARD_HEART)' in g
 for d in ('east','west','north'):
  t=(ROOT/'docs/round364-evidence'/f'{d}-event.c').read_text();t=t[t.index('  FieldCamera_MoveWithinMapBounds'):t.index('  Event_End();')];t=t.replace('  FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);\n','');t=re.sub(r'  Event_ShowMessageAndWait\(([^\n]+)\);\n',lambda m: ('  GameFlag_Set(FLAG_DARK_HEART_SPEAKING);\n' if m[1].startswith('ACTOR_WEYARD_HEART') else '')+m[0]+'  Portrait_CloseWindow(0);\n  Portrait_CloseWindow(1);\n'+('  GameFlag_Clear(FLAG_DARK_HEART_SPEAKING);\n' if m[1].startswith('ACTOR_WEYARD_HEART') else ''),t);assert ''.join('  '+l+'\n' for l in t.splitlines()) in g
def test_callback():
 p='games/tbs/src/scene/suhalla_desert.c';live=(ROOT/p).read_text();s=subprocess.check_output(['git','show',TIP+':'+p],cwd=ROOT,text=True);a=s.index('  if (GameFlag_Get('+FLAG+')) {');b=s.index('  Event_SetMessageId(recognized ? MsgWeyardHeartDesertReunionSearch',a);assert s[:a]+s[b:]==old(p);assert 'MsgAjaHeartRecallIsaac' in s[a:b] and 'MsgAjaHeartRecallReply' in s[a:b];assert s[a:b] in live
def test_append_only():
 catalogue_delta(BASE,TIP,7)
 p='games/tbs/include/flags.h';s=(ROOT/p).read_text();assert s.startswith(old(p));assert s.count('#define '+FLAG+' 0xbc6')==1
