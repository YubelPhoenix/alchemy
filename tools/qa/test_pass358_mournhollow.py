"""Mournhollow native resource links, entrance reciprocity, collision and ambush transaction guards."""
from pathlib import Path
import sys,unittest,re,hashlib,json,subprocess
from collections import deque
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/qa/map_graphics'))
import viewer
from test_pass295_continuity import section,run_c

def reachable(d,start):
 w,h=[v//2 for v in d['header'][2:4]]
 assert d['cells'][start[1]*128+start[0]][1]==0
 q=deque([start]);seen={start}
 while q:
  x,y=q.popleft()
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
   a,b=x+dx,y+dy
   if 0<=a<w and 0<=b<h and (a,b) not in seen and d['cells'][b*128+a][1]==0:
    seen.add((a,b));q.append((a,b))
 return seen

def adjacent(c,seen):
 x,y=c;return any((x+dx,y+dy) in seen for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)])

class Mournhollow(unittest.TestCase):
 def test_original_five_maps_preserved(self):
  p=viewer.Project(ROOT);ext=p.load(225);seen=reachable(ext,(14,21));code=(ROOT/'games/tbs/src/scene/gaol.c').read_text();rules=(ROOT/'games/tbs/src/overworld/scene_rules.s').read_text()
  self.assertTrue(adjacent((14,23),seen));self.assertTrue(adjacent((12,13),seen));self.assertFalse(p.render(225)[1]);self.assertEqual(hashlib.sha256(json.dumps(sorted((x,y) for x,y in reachable({**ext,"cells":viewer.grid(subprocess.check_output(["git","show","e7eed6012c:games/tbs/src/map/map_editor_mournhollow/map.txt"],cwd=ROOT,text=True))[1]},(14,21)) if x<30 and (x,y) not in {(29,8),(29,18)}),separators=(',',':')).encode()).hexdigest(),'6bc340c26f759d1bae2ab7e0e8a58ca2dfe548ed4801f5a986dc41c0aa95eed0')
  for i,name,(x,y),spawn,note in [(226,'MournhollowRecords',(5,8),(5,11),(11,8)),(227,'MournhollowCottage',(15,7),(6,12),(7,8)),(228,'MournhollowHome',(25,18),(9,13),(8,10)),(229,'MournhollowProvisioner',(25,7),(9,15),(12,10))]:
   k=i-224;d=p.load(i);r=reachable(d,spawn)
   self.assertEqual(ext['cells'][(y-1)*128+x][1],k);self.assertIn((x,y),seen);self.assertEqual(d['cells'][note[1]*128+note[0]][1],50);self.assertTrue(adjacent(note,r));self.assertTrue(any(c[1]==1 and adjacent((j%128,j//128),r) for j,c in enumerate(d['cells'])))
   self.assertIn(f'SCENE_EXIT({k},{name},1)',code);self.assertIn(f'SCENE_EXITS({name}),SCENE_EXIT(1,Mournhollow,{k})',code);self.assertIn(f'scene_name {name}, -1, ',rules);self.assertFalse(p.render(i)[1])
 def test_world_transaction(self):
  s=(ROOT/'games/tbs/src/scene/world_map.c').read_text();self.assertIn('SCENE_EXIT(WORLD_MAP_TO_MOURNHOLLOW, Mournhollow, 1)',s);self.assertIn('WORLD_MAP_FROM_MOURNHOLLOW, CONDITION_ALWAYS, 5482, 0, 1940',s);self.assertIn('SPRITE_WORLD_MAP_STUMP_VILLAGE, IF_FLAG_SET(FLAG_GAOL_ARCHIVE_READ)',s);self.assertIn('STEP_TRIGGER_AREA(ACTOR_TO_MOURNHOLLOW)',s)
 def test_ambush_exact_request(self):
  code=section('bilibin.c','  oldSpecial = gSaveBlock.special;\n  oldMusic = gSaveBlock.battleMusic;\n  Field_RequestBattleFromEncounterTable(ENCOUNTER_ZONE_ASH_BARRICADE_AMBUSH','  Event_End();')
  run_c('''#include <assert.h>
#include <stdint.h>
typedef intptr_t s32;typedef short s16;
static char SceneId_BilibinBarricade;
enum{ENCOUNTER_ZONE_ASH_BARRICADE_AMBUSH=7,FORMATION_ASH_BARRICADE_AMBUSH=401,FLAG_WEYARD_ASH_AMBUSH_PENDING=1,BILIBIN_BARRICADE_AFTER_ASH_AMBUSH=95,BATTLE_TYPE_SCRIPTED=1,TRANSITION_WINDOW=1,WINDOW_TRANSITION_BARS=2};
#define SCENE_TRANSITION(a,b) ((a)+(b))
static struct{int encounter,transition;} fw,*gFieldWork=&fw;
static struct{int sequenceResult;s16 special,battleMusic;}gSaveBlock;
static int valid,pending,dest,defeat,btype;
static void Field_RequestBattleFromEncounterTable(int z,int i){assert(z==7&&i==0);fw.encounter=valid?401:400;gSaveBlock.special=55;gSaveBlock.battleMusic=22;}
static void GameFlag_Set(int f){assert(f==1);pending++;}
static void Event_SetAfterBattleDestination(s32 s,int e){assert(s==(s32)&SceneId_BilibinBarricade&&e==95);dest++;}
static void Event_SetDefeatDestination(int s,int e){assert(s==-1&&e==-1);defeat++;}
static void Battle_SetType(int t){assert(t==1);btype++;}
static void request(void){s16 oldSpecial,oldMusic;\n'''+code+'''\n}
int main(void){for(valid=0;valid<2;valid++){pending=dest=defeat=btype=0;fw.encounter=fw.transition=0;gSaveBlock.sequenceResult=2;gSaveBlock.special=12;gSaveBlock.battleMusic=15;request();assert(pending==valid&&dest==valid&&defeat==valid&&btype==valid);assert(fw.encounter==(valid?401:0));assert(gSaveBlock.sequenceResult==(valid?0:2));assert(gSaveBlock.special==(valid?55:12));assert(gSaveBlock.battleMusic==(valid?22:15));}return 0;}
''')
  before=section('bilibin.c','static void Bilibin_AshAmbush(void) {','  Event_Start();');self.assertIn('FLAG_WEYARD_ASH_AMBUSH_PENDING',before);self.assertIn('gFieldWork->encounter != 0',before);self.assertIn('FLAG_LINK_BATTLE',before)
if __name__=='__main__':unittest.main()
