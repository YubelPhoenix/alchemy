"""Exact-source host checks; native visual and combat acceptance are separate."""
import unittest
from test_pass295_continuity import section, run_c, SC
class Pass300(unittest.TestCase):
 def test_mogall_marker(self):
  body=section('mogall_forest.c','static void MogallForest_UpdateTrailMarker(void) {','// A fresh Killer Ape victory exposes a stranded traveler')
  run_c('''#include <assert.h>
#include <stddef.h>
#define PIXELS(x) ((x)*65536)
enum {ACTOR_THIRD_AREA_TRAIL_GLINT,ACTOR_NOT_TARGETED=8,FLAG_WEYARD_MOGALL_RECORD_PENDING,SPRITE_COLOR_NORMAL,SPRITE_COLOR_HIDDEN};
struct Actor {int collisionFlags;struct{int fixed;}y;}marker;
static int exists,pending,x,z,color,flags;
static struct Actor *Actor_GetById(int a){assert(!a);return exists?&marker:NULL;}
static void Actor_SetSpriteFlags(struct Actor *a,int f){assert(a==&marker);flags=f;}
static void Actor_SetPosition(int a,int xx,int zz){assert(!a);x=xx;z=zz;}
static void Actor_ConfigureSpriteColor(int a,int c){assert(!a);color=c;}
static int GameFlag_Get(int f){assert(f==FLAG_WEYARD_MOGALL_RECORD_PENDING);return pending;}
'''+body+'''
int main(void){exists=0;x=123;MogallForest_UpdateTrailMarker();assert(x==123);exists=1;
for(int p=0;p<2;p++){pending=p;MogallForest_UpdateTrailMarker();assert(marker.collisionFlags==ACTOR_NOT_TARGETED&&!flags);assert(x==PIXELS(p?168:-64)&&z==PIXELS(p?472:-64));assert(color==(p?SPRITE_COLOR_NORMAL:SPRITE_COLOR_HIDDEN));if(p)assert(marker.y.fixed==PIXELS(12));}pending=0;MogallForest_UpdateTrailMarker();assert(color==SPRITE_COLOR_HIDDEN);return 0;}
''')
  source=(SC/'mogall_forest.c').read_text();self.assertIn('SPRITE_SPARKLE, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND',source)
  self.assertIn('GameFlag_Clear(FLAG_WEYARD_MOGALL_RECORD_PENDING);\n  MogallForest_UpdateTrailMarker();',source)
 def test_heart_map_leverage(self):
  body=section('suhalla_desert.c','  // Isaac recalls her own investigation','  // Isaac can offer the physical survey findings')
  run_c('''#include <assert.h>
enum{FLAG_WEYARD_PAIR_KALAY,FLAG_WEYARD_HEART_MAP_WITNESSED,MsgWeyardHeartMapLeverageIsaac,MsgWeyardHeartMapLeverageReply,ACTOR_PARTY_LEADER};
static int f[2],msg,count;
static int GameFlag_Get(int v){return f[v];}
static void Event_SetMessageId(int m){msg=m;}
#define SPEAKER_WINDOW_BOTTOM_BAND 0xc000
static void Event_ShowMessageThenWait(int a,int b,int c){assert(a==(ACTOR_PARTY_LEADER|0xc000)&&!b&&c==2&&msg==MsgWeyardHeartMapLeverageIsaac);count++;}
static void SuhallaDesert_HeartSays(int framing){assert(framing==0xc000);assert(msg==MsgWeyardHeartMapLeverageReply&&count==1);count++;}
static void callback(void){'''+body+'''}
int main(void){for(int a=0;a<2;a++)for(int b=0;b<2;b++){f[0]=a;f[1]=b;count=0;callback();assert(count==2*(a||b));}return 0;}
''')
