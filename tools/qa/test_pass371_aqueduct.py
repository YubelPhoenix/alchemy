"""Aqueduct exact-source event and packed-grid tests; not emulator acceptance."""
import re, unittest
from test_pass295_continuity import SC,section,run_c

class Pass371(unittest.TestCase):
 def test_drain_order_and_reward(self):
  code=section('gaol.c','static void AqueductWest(void) {','static const struct SceneEntrance aqueductGalleryEntrances')
  ids=sorted(set(re.findall(r'(?:FLAG_\w+|Msg\w+|ITEM_\w+|SE_\w+)',code)))
  run_c('''#include <assert.h>\n#include <string.h>\nenum{'''+','.join(ids)+'''};
static int f[64],started,ended,patches[3],full,items,attempts,msg;
static const int sAqueductWest[]={0},sAqueductEast[]={1},sAqueductRegulator[]={2};
static void Apply(const int *s){patches[*s]++;}
static int GameFlag_Get(int x){return f[x];}static void GameFlag_Set(int x){f[x]=1;}
static void Event_Start(void){started++;}static void Event_End(void){ended++;}
static void Event_PlaySong(int x){assert(x==SE_SWITCH);}
static void FieldMessage_Show(int x,int v){assert(v==1);msg=x;}
static int PartyInventory_Add(int x){assert(x==ITEM_VIAL);attempts++;if(full)return -1;items++;return 0;}
'''+code+'''
int main(void){
 AqueductEast();assert(!f[FLAG_AQUEDUCT_EAST]&&!patches[1]);AqueductOutlet();assert(!f[FLAG_AQUEDUCT_OUTLET]);AqueductInspect();assert(!f[FLAG_AQUEDUCT_INSPECTED]);
 AqueductWest();AqueductWest();assert(f[FLAG_AQUEDUCT_WEST]&&patches[0]==1);AqueductEast();assert(!f[FLAG_AQUEDUCT_EAST]);
 AqueductOutlet();AqueductOutlet();assert(f[FLAG_AQUEDUCT_OUTLET]);AqueductEast();AqueductEast();assert(f[FLAG_AQUEDUCT_EAST]&&patches[1]==1);AqueductInspect();assert(f[FLAG_AQUEDUCT_INSPECTED]);
 AqueductReward();assert(!attempts);AqueductDrain();assert(!f[FLAG_AQUEDUCT_DRAINED]&&!patches[2]);AqueductGauge();assert(f[FLAG_AQUEDUCT_GAUGE]);AqueductDrain();AqueductDrain();assert(f[FLAG_AQUEDUCT_DRAINED]&&patches[2]==1);
 full=1;AqueductReward();assert(attempts==1&&!items&&!f[FLAG_AQUEDUCT_REWARD]);full=0;AqueductReward();AqueductReward();assert(attempts==2&&items==1&&f[FLAG_AQUEDUCT_REWARD]);assert(started==ended);return 0;}
''')
 def test_state_strips_and_routes(self):
  root=SC.parents[1];t=(SC/'aqueduct_strips.inc').read_text();g=(root/'src/map/map_editor_aqueductgallery/map.txt').read_text().splitlines()[1:];q=(root/'src/map/map_editor_aqueductregulator/map.txt').read_text().splitlines()[1:]
  def grid(lines):return [[tuple(int(x,16) for x in c.split(':')) for c in l.split()] for l in lines]
  def apply(a,pname,w,h):
   p=t.split(' '+pname+'[] = {')[1].split('};')[0]
   count=0
   for sx,sy,n,x,y in [tuple(map(int,m)) for m in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}',p)]:
    assert sx>=64 and sy>=30 and sx+n<=128
    assert any(ox<=x and x+n<=ox+w and oy<=y<oy+h for ox,oy in ((0,0),(w,0),(0,h)))
    a[y][x:x+n]=a[sy][sx:sx+n];count+=n
   return count
  a=grid(g);self.assertEqual(a[0][15][1],255);self.assertEqual(a[9][7][2],0)
  self.assertEqual(apply(a,'sAqueductWest',32,28),108);self.assertEqual(a[9][7][1:],(51,1));self.assertEqual(a[0][15][1],255)
  self.assertEqual(apply(a,'sAqueductEast',32,28),92);self.assertEqual(a[0][15][1],2);self.assertEqual(a[9][20][1:],(53,1));self.assertEqual(a[27][15][1],255)
  b=grid(q);self.assertEqual(b[10][16][1],255);self.assertEqual(apply(b,'sAqueductRegulator',24,20),42);self.assertEqual(b[10][16][1],0)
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
   for label,patchnames,box in [('Field_AqueductGallery',['sAqueductWest','sAqueductEast'],(320,320,400,368)),('Field_AqueductRegulator',['sAqueductRegulator'],(208,128,288,208))]:
    idx=next(i for i,row in enumerate(p.rows) if row[0]==label)
    d=p.load(idx); self.assertEqual(p.rows[idx][2:],p.rows[57][2:]);self.assertEqual(d['animText'],source['animText']);self.assertEqual(d['ramPath'],source['ramPath'])
    self.assertEqual(d['shapes'][1],[0,0,0,0]);cells=copy.deepcopy(d['cells'])
    for patch in [None]+patchnames:
     if patch:
      chunk=strip.split(' '+patch+'[] = {')[1].split('};')[0]
      for sx,sy,n,x,y in [tuple(map(int,m)) for m in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}',chunk)]:cells[y*128+x:y*128+x+n]=d['cells'][sy*128+sx:sy*128+sx+n]
     self.assertTrue(all((m&4095)<len(d['mt']) and sh<len(d['shapes']) for m,b,sh in cells))
     frames=[]
     for tick in (1,16,31,46):
      report={};image,missing,_=p.render_detailed(idx,animation_ticks=tick,animation_report=report,scene_data=dict(d,cells=cells));self.assertFalse(missing);self.assertEqual(report['channels'],9);frames.append(image.convert('RGB').crop(box))
     self.assertTrue(all(ImageChops.difference(frames[0],f).getbbox() for f in frames[1:]),(label,patch,'water pixels did not animate'))
  finally:sys.path.pop(0)
