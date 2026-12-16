"""Exact-source R365 guard, append-only and witness checks."""
import re, subprocess
from test_pass295_continuity import ROOT,SC,section,run_c
from round_source_scope import catalogue_delta
TIP="2bec485bb9"
BASE='1f44cc33e6'; FLAG='FLAG_ASH_HEART_ALTIN_MET'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def test_gate():
 g=section('altin.c','static s32 Altin_ShouldMeetAshHeart(void)','const struct ActorTemplate *Scene_GetActorTemplates');names=list(dict.fromkeys(re.findall(r'GameFlag_Get\((FLAG_\w+)\)',g)));req=['FLAG_ALTIN_MINE_FIRST_DRAIN','FLAG_ALTIN_MINE_SECOND_DRAIN','FLAG_ALTIN_MINE_THIRD_DRAIN','FLAG_HYDROS_STATUES_DEFEATED','FLAG_WEYARD_ASH_EARLY','FLAG_WEYARD_PAIR_EARLY'];forbid=['FLAG_DARK_ASH_JENNA_LAMAKAN_MET','FLAG_LAMAKAN_MANTICORE_BEATEN','FLAG_KALAY_REACHED','FLAG_COLOSSO_OVER','FLAG_DARK_HEART_FOUGHT','FLAG_DARK_HEART_BEATEN','FLAG_DARK_RIFT_BEATEN',FLAG];expected=' && '.join(['GameFlag_Get('+f+')' for f in req]+['!GameFlag_Get('+f+')' for f in forbid]);run_c('#include <assert.h>\ntypedef int s32;\nenum{'+','.join(names)+'};\nstatic int bits;\nstatic int GameFlag_Get(int f){return (bits>>f)&1;}\n'+g+'\nint main(void){for(bits=0;bits<'+str(1<<len(names))+';bits++)assert(!!Altin_ShouldMeetAshHeart()==!!('+expected+'));return 0;}')
def test_scene():
 s=(SC/'altin.c').read_text();g=section('altin.c','static void Altin_AshHeartExchange(void)','// Optional: Kegare takes');assert g.count('MsgAshHeartAltinIsaacEnd')==2;assert g.rindex('MsgAshHeartAltinIsaacEnd')<g.index('GameFlag_Set('+FLAG+')');assert g.count('Actor_ReleaseById(ACTOR_WEYARD_HEART_ROAD)')==2;assert 'Actor_ReleaseById(ACTOR_WEYARD_ASH_ROAD)' in g;assert 'TRIGGER_TALK, ACTOR_WEYARD_HEART_ROAD' not in s;assert 'FieldCamera_FollowActor(ACTOR_PARTY_LEADER, 1);' in g
 defcheck='Actor_GetById(ACTOR_WEYARD_HEART_ROAD)->collisionFlags |= ACTOR_NOT_TARGETED;';assert defcheck in s

def test_callback():
 p='games/tbs/src/scene/lamakan_desert.c';s=subprocess.check_output(['git','show',TIP+':'+p],cwd=ROOT,text=True);a=s.index('  if (GameFlag_Get('+FLAG+')) {');b=s.index('  Event_SetMessageId(MsgDarkLamakanJennaUndo);',a);assert s[:a]+s[b:]==old(p);assert 'MsgAshHeartLamakanIsaac' in s[a:b] and 'MsgAshHeartLamakanAsh' in s[a:b];assert (ROOT/p).read_text().count(s[a:b])==1
def test_append_only():
 catalogue_delta(BASE,TIP,11)
 p='games/tbs/include/flags.h';s=(ROOT/p).read_text();assert s.startswith(old(p));assert s.count('#define '+FLAG+' 0xbc7')==1
