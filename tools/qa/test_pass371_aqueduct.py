"""Aqueduct exact-source event and packed-grid tests; not emulator acceptance."""
import re, unittest
from test_pass295_continuity import SC,section,run_c

class Pass371(unittest.TestCase):
 def test_drain_order_and_reward(self):
  code=section('gaol.c','static void AqueductWest(void) {','static const struct SceneEntrance aqueductGalleryEntrances')
  # The guardian's own scene is run in test_aqueduct_guardian.py; here it only has to come before the first reward.
  a=code.index('/* The Cistern Beast');code=code[:a]+'static int met;static void AqueductGuardian(void){met++;}\n'+code[code.index('static void AqueductReward(void)'):]
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ITEM_\w+|SE_\w+)',code)))
  run_c('''#include <assert.h>\n#include <string.h>\nenum{'''+','.join(ids)+'''};
static int f[64],started,ended,patches[4],full,items,ring,attempts,msg;
static const int sAqueductWest[]={0},sAqueductEast[]={1},sAqueductRegulator[]={2},sAqueductOutlet[]={3};
static void Apply(const int *s){patches[*s]++;}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){started++;}static void Event_End(void){ended++;}
static void Event_PlaySong(int x){assert(x==SE_SWITCH);}
static void FieldMessage_Show(int x,int v){assert(v==1);msg=x;}
static int PartyInventory_Add(int x){assert(x==ITEM_VIAL||x==ITEM_REGULATOR_RING);attempts++;if(full)return -1;if(x==ITEM_VIAL)items++;else ring++;return 0;}
'''+code+'''
int main(void){
 AqueductEast();assert(!f[FLAG_AQUEDUCT_EAST]&&!patches[1]);AqueductOutlet();assert(!f[FLAG_AQUEDUCT_OUTLET]&&!patches[3]);AqueductInspect();assert(!f[FLAG_AQUEDUCT_INSPECTED]);
 AqueductWest();AqueductWest();assert(f[FLAG_AQUEDUCT_WEST]&&patches[0]==1);AqueductEast();assert(!f[FLAG_AQUEDUCT_EAST]);
 AqueductOutlet();AqueductOutlet();assert(f[FLAG_AQUEDUCT_OUTLET]&&patches[3]==1);AqueductEast();AqueductEast();assert(f[FLAG_AQUEDUCT_EAST]&&patches[1]==1);AqueductInspect();assert(f[FLAG_AQUEDUCT_INSPECTED]);
 AqueductReward();assert(!attempts);AqueductDrain();assert(!f[FLAG_AQUEDUCT_DRAINED]&&!patches[2]);AqueductGauge();assert(f[FLAG_AQUEDUCT_GAUGE]);AqueductDrain();AqueductDrain();assert(f[FLAG_AQUEDUCT_DRAINED]&&patches[2]==1);
 AqueductReward();assert(met==1&&!attempts);f[FLAG_AQUEDUCT_GUARDIAN_CLEARED]=1;
 full=1;AqueductReward();assert(attempts==1&&!items&&!ring&&!f[FLAG_AQUEDUCT_REWARD]&&!f[FLAG_AQUEDUCT_RING_CLAIMED]);full=0;AqueductReward();assert(attempts==2&&ring==1&&!items&&f[FLAG_AQUEDUCT_RING_CLAIMED]&&!f[FLAG_AQUEDUCT_REWARD]);
 full=1;AqueductReward();assert(!items&&ring==1&&!f[FLAG_AQUEDUCT_REWARD]);full=0;AqueductReward();AqueductReward();assert(attempts==4&&items==1&&ring==1&&f[FLAG_AQUEDUCT_REWARD]);
 /* Legacy save already claimed Vial, but not the new item. */
 f[FLAG_AQUEDUCT_RING_CLAIMED]=0;ring=0;AqueductReward();AqueductReward();assert(attempts==5&&items==1&&ring==1&&f[FLAG_AQUEDUCT_RING_CLAIMED]);assert(started==ended);return 0;}
''')
 def test_state_strips_and_routes(self):
  root=SC.parents[1];t=(SC/'aqueduct_strips.inc').read_text();g=(root/'src/map/map_editor_aqueductgallery/map.txt').read_text().splitlines()[1:];q=(root/'src/map/map_editor_aqueductregulator/map.txt').read_text().splitlines()[1:]
  def grid(lines):return [[tuple(int(x,16) for x in c.split(':')) for c in l.split()] for l in lines]
  def apply(a,pname,w,h):
   p=t.split(' '+pname+'[] = {')[1].split('};')[0]
   count=0
   for sx,sy,n,x,y in [tuple(map(int,m)) for m in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}',p)]:
    # The spare source rows lie outside the map's three layer windows and inside the 128x128 grid. (Was "sx>=64
    # and sy>=30": the rebuilt gallery's statepack puts its spare area right of the windows, at x>=2W.)
    assert sx+n<=128 and sy<128 and not any(ox<=sx<ox+w and oy<=sy<oy+h or ox<sx+n<=ox+w and oy<=sy<oy+h for ox,oy in ((0,0),(w,0),(0,h)))
    assert any(ox<=x and x+n<=ox+w and oy<=y<oy+h for ox,oy in ((0,0),(w,0),(0,h)))
    a[y][x:x+n]=a[sy][sx:sx+n];count+=n
   return count
  a=grid(g);self.assertEqual(a[0][15][1],255);self.assertEqual(a[15][10][1],255)
  # Permanent intakes and collector remain wet in every state. West/east controls and
  # the outfall change only at their intended stage; no pipe graphics remain.
  from collections import deque
  def walkable(x,y):return 0<=x<32 and 0<=y<28 and a[y][x][1] in (0,2)
  def reachable(target):
   todo=deque([(15,26)]);seen=set(todo)
   while todo:
    x,y=todo.popleft()
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
     q=(x+dx,y+dy)
     if q not in seen and walkable(*q):seen.add(q);todo.append(q)
   return target in seen
  permanent={(x,y):a[y][x] for x in (5,8,11,13,18,21,24,26) for y in (6,7,8)}
  self.assertTrue(reachable((15,18)));self.assertFalse(reachable((11,15)));self.assertFalse(reachable((15,0)))
  self.assertGreater(apply(a,'sAqueductWest',32,28),0);self.assertEqual(a[15][10][1:],(51,1));self.assertTrue(reachable((11,15)));self.assertEqual(a[0][15][1],255)
  self.assertEqual(a[25][21][0],0x41c6);self.assertGreater(apply(a,'sAqueductOutlet',32,28),0);self.assertIn(a[25][21][0],(0x2c,0x2d));self.assertEqual(a[25][21][1],255)
  self.assertGreater(apply(a,'sAqueductEast',32,28),0);self.assertEqual(a[0][15][1],2);self.assertEqual(a[13][21][1:],(53,1));self.assertEqual(a[27][15][1:],(1,1));self.assertEqual(a[27][16][1:],(1,1));self.assertTrue(reachable((20,14)));self.assertTrue(reachable((15,0)))
  self.assertTrue(all(a[y][x]==v for (x,y),v in permanent.items()))
  self.assertFalse(any((a[y][x][0]&4095) in (0x60,0x61,0x9a) for y in range(28) for x in range(32)))
  b=grid(q);self.assertEqual(b[10][16][1],255);self.assertGreater(apply(b,'sAqueductRegulator',24,20),0);self.assertEqual(b[10][16][1],0);self.assertEqual(b[10][15][1:],(52,1));self.assertEqual(b[10][18][1],255)
  code=(SC/'gaol.c').read_text();self.assertIn('SCENE_EXIT(2,AqueductRegulator,1)',code);self.assertIn('SCENE_EXIT(1,AqueductGallery,2)',code);self.assertIn('IF_FLAG_SET(FLAG_AQUEDUCT_INSPECTED),2',code)
  self.assertIn('GameFlag_Get(FLAG_AQUEDUCT_WEST)&&GameFlag_Get(FLAG_AQUEDUCT_OUTLET)&&GameFlag_Get(FLAG_AQUEDUCT_EAST)',code)
 def test_story_correction(self):
  text=(SC.parents[1]/'text/en.po').read_text();assert '"Give us the Stars, and\\n"\n"your friends will live.{end_wait}"' in text;assert '"You said our friends\\n"\n"would be safe if we\\n"\n"handed over the Stars.{page_break}You promised.{end_wait}"' in text
  code=(SC/'sol_sanctum_elemental_star_room.c').read_text();self.assertIn('Actor_SetPosition(ACTOR_FELIX, PIXELS(392), PIXELS(454))',code)

 def test_native_tileset_animation_and_valid_shapes_all_states(self):
  import copy, sys
  from pathlib import Path
  from PIL import ImageChops
  repo=SC.parents[3];sys.path.insert(0,str(repo/'tools/qa/map_graphics'))
  try:
   import viewer
   p=viewer.Project(repo); source=p.load(57)
   strip=(SC/'aqueduct_strips.inc').read_text()
   for label,patchnames,box in [('Field_AqueductGallery',['sAqueductWest','sAqueductOutlet','sAqueductEast'],(288,96,432,144)),('Field_AqueductRegulator',['sAqueductRegulator'],(288,96,304,208))]:
    idx=next(i for i,row in enumerate(p.rows) if row[0]==label)
    d=p.load(idx); self.assertEqual(p.rows[idx][2:],p.rows[57][2:]);self.assertEqual(d['animText'],source['animText']);self.assertEqual(d['ramPath'],source['ramPath'])
    cells=copy.deepcopy(d['cells'])
    # Control and exit cells stand on a flat shape. (Was "shape index 1 is flat": the rebuilt gallery's table
    # numbers its flat shape 0. Claude, Dec 8.)
    self.assertTrue(all(d['shapes'][sh]==[0,0,0,0] for m,b,sh in cells if b in (1,2,50,51,52,53,54)))
    for patch in [None]+patchnames:
     if patch:
      chunk=strip.split(' '+patch+'[] = {')[1].split('};')[0]
      for sx,sy,n,x,y in [tuple(map(int,m)) for m in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}',chunk)]:cells[y*128+x:y*128+x+n]=d['cells'][sy*128+sx:sy*128+sx+n]
     self.assertTrue(all((m&4095)<len(d['mt']) and sh<len(d['shapes']) for m,b,sh in cells))
     frames=[]
     for tick in (1,16,31,46):
      report={};image,missing,_=p.render_detailed(idx,animation_ticks=tick,animation_report=report,scene_data=dict(d,cells=cells));self.assertFalse(missing);self.assertEqual(report['channels'],9);frames.append(image.convert('RGB'))
     for region in [box]+([(x*16,32,(x+3)*16,96) for x in (5,11,18,24)] if label=='Field_AqueductGallery' else [(64,32,112,96),(208,32,288,96)]):
      self.assertTrue(all(ImageChops.difference(frames[0].crop(region),f.crop(region)).getbbox() for f in frames[1:]),(label,patch,region,'water pixels did not animate'))
  finally:sys.path.pop(0)
