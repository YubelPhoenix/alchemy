"""Exact source and native map layout guards; runtime remains separate."""
import unittest,sys
from test_pass295_continuity import ROOT,SC,section,run_c
sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'))
import viewer

class Pass347(unittest.TestCase):
 def test_blackmere_unlock(self):
  src=section('world_map.c','  GameFlag_Set(FLAG_WORLD_MAP_ORDINARY_ACTORS);','/// Chooses a passage exit')
  code=src[:src.index('  return gWorldMapActorTemplates;')]
  run_c('''#include <assert.h>
enum{FLAG_WORLD_MAP_ORDINARY_ACTORS,FLAG_SATUROS_BEATEN_AT_MERCURY,FLAG_KOLIMA_CURSE_LIFTED,FLAG_BLACKMERE_PREVIEW};
static int f[4];static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void unlock(void){'''+code+'''}
int main(void){for(int mercury=0;mercury<2;mercury++)for(int kolima=0;kolima<2;kolima++)for(int old=0;old<2;old++){f[0]=0;f[1]=mercury;f[2]=kolima;f[3]=old;unlock();assert(f[0]&&f[3]==(old||(mercury&&kolima)));}return 0;}
''')
  s=section('world_map.c','const struct ActorTemplate *WorldMap_GetActorTemplates(void) {','/// Chooses a passage exit')
  self.assertGreater(s.index('GameFlag_Set(FLAG_BLACKMERE_PREVIEW)'),s.index('return gWorldMapActorTemplatesMiaMenardi;'))
 def test_gaol_escort(self):
  code=section('gaol.c','static void DepotGaolEscort(void) {','/* No one is promised a restored name')
  run_c('''#include <assert.h>
enum{FLAG_BLACKMERE_DEPOT_COMPARED,MsgWeyardBlackmereGaolChoice,ACTOR_FIRST_PLACED,ACTOR_PARTY_LEADER,SE_MAP_EXIT};
static int flag,choice,start,end,asked,exits,songs;
static int GameFlag_Get(int x){assert(x==FLAG_BLACKMERE_DEPOT_COMPARED);return flag;}
static void Event_Start(void){start++;}static void Event_End(void){end++;}
static void Event_SetMessageId(int m){assert(m==MsgWeyardBlackmereGaolChoice);}
static void Event_OpenMessage(int a,int v){assert(a==ACTOR_FIRST_PLACED&&!v);}
static int Event_AskYesNoWithActorAnimation(int a,int v){assert(a==ACTOR_PARTY_LEADER&&!v);asked++;return choice;}
static void Event_PlaySong(int m){assert(m==SE_MAP_EXIT);songs++;}
static void Import_EventSetExitRequest(int e){assert(e==2);exits++;}
'''+code+'''
int main(void){for(flag=0;flag<2;flag++)for(choice=0;choice<2;choice++){start=end=asked=exits=songs=0;DepotGaolEscort();assert(start==flag&&end==flag&&asked==flag);assert(exits==(flag&&!choice)&&songs==exits);}return 0;}
''')
  s=(SC/'gaol.c').read_text();self.assertIn('SCENE_EXIT(2,GaolIntake,1)',s);self.assertIn('SCENE_EXITS(GaolIntake),SCENE_EXIT(1,Blackmere,7)',s)  # R664: out of the gaol onto the lake road;self.assertNotIn('SCENE_EXIT(1,Bilibin,BILIBIN_FROM_WORLD_MAP)',s)
  self.assertLess(s.index('EVENT(DepotGaolEscort)'),s.index('EVENT(DepotClerk)'))
 def test_arrival_cells_and_sarah_callback(self):
  p=viewer.Project(ROOT)
  for idx,x,y in [(214,13,21),(217,8,12),(216,14,22)]:
   d=p.load(idx); self.assertEqual(d['cells'][128*y+x][1:],(0,0))
  s=(SC/'kalay.c').read_text()
  self.assertIn('GameFlag_Get(FLAG_LAMAKAN_UPPER_TRACE_RECORDED) &&',s)
  self.assertIn('!GameFlag_Get(FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED)',s)
  self.assertIn('GameFlag_Set(FLAG_WEYARD_SARAH_UPPER_TRACE_SHARED)',s)

if __name__=='__main__':unittest.main()
