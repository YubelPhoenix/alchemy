"""Eventforge courtyard scene: exact generated source, original dialogue/trigger guards, executable order."""
from round_anchor import anchored
import json,re,subprocess,sys
from test_pass295_continuity import ROOT, run_c
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/ashfall_devkit/map_factory')]
import eventforge,mapfab
SC='games/tbs/src/scene/babi_palace.c'
BASE='24e183ab49b659d3f6394302e7c71bf2061c68be'
START='static void BabiPalace_WitnessAjaSupply(void) {'
END='/// Returns the triggers for the scene'
def parts(s):
 a=s.index(START);b=s.index(END,a);return s[:a],s[a:b],s[b:]

@anchored("593db2c7b16cc55d352f6393af31e99fe0d5df52")
def test_scope_and_order():
 old=subprocess.check_output(['git','show',BASE+':'+SC],cwd=ROOT,text=True)
 a,b,c=parts(old);x,y,z=parts((ROOT/SC).read_text());assert (a,c)==(x,z)
 calls=lambda s:re.findall(r'Event_(?:SetMessageId|ShowMessageAndWait|Start|End)\([^;]*\);|GameFlag_Set\([^;]*\);',s)
 assert calls(b)==calls(y)
 assert (ROOT/'games/tbs/text/en.po').read_bytes()==subprocess.check_output(['git','show',BASE+':games/tbs/text/en.po'],cwd=ROOT)
 assert y.index('MsgWeyardAjaPalaceIsaac01')<y.index('Actor_FaceActor(ACTOR_COURTYARD_AJA, ACTOR_PARTY_LEADER, 8)')<y.index('MsgWeyardAjaPalaceAja02')
 assert y.index('EMOTE_ELLIPSIS')<y.index('FACING_EAST')<y.index('MsgWeyardAjaPalaceQuartermaster03')

@anchored("593db2c7b16cc55d352f6393af31e99fe0d5df52")
def test_generated_scene_and_camera():
 ev=json.loads((ROOT/'docs/aja/palace-round158-beats.json').read_text());assert not eventforge.check(ev,walkable=eventforge.map_walkable(ev['map']))
 _,body,_=parts((ROOT/SC).read_text());generated=eventforge.to_c(ev).split('  Event_Start();\n')[1].split('  Event_End();')[0];assert generated in body
 assert not any('walk' in b or 'together' in b for b in ev['beats'])
 p=mapfab.project();assert p.rows[0x7d][0]==ev['map'];s=mapfab.Source.get('map_122');assert (s.W*16,s.H*16)==(384,448)
 # Camera engine clamps ground-level z to H-64, x to [120,W-120].
 x,z=ev['beats'][0]['camera'];z=min(z,s.H*16-64);x=min(max(120,x),s.W*16-120)
 assert (x-120,z-96,x+120,z+64)==(120,288,360,448)
 for ax,az in [(240,408),(240,384)]:
  assert x-120+16<=ax<=x+120-16 and z-96+32<=az<=z+64-16
  assert eventforge.map_walkable(ev['map'])(ax,az)

@anchored("593db2c7b16cc55d352f6393af31e99fe0d5df52")
def test_actual_c_lifecycle_and_reaction_order():
 _,body,_=parts((ROOT/SC).read_text()); names=re.findall(r'Event_SetMessageId\((\w+)\);',body)
 run_c('''#include <assert.h>
#define PIXELS(x) (x)
enum {ACTOR_PARTY_LEADER,ACTOR_COURTYARD_AJA,ACTOR_COURTYARD_QUARTERMASTER,FACING_EAST,EMOTE_IN_FRONT=256,EMOTE_QUESTION=1,EMOTE_ELLIPSIS=5,FLAG_WEYARD_AJA_SUPPLY_WITNESSED=0xa1a};
enum {'''+','.join(names)+'''};
static int phase, count, msg, emotes, turns, waits, camera, seen;
static void Event_Start(void){assert(!phase);phase=1;}
static void Event_End(void){assert(phase==1&&seen&&camera==2&&count==7);phase=2;}
static void FieldCamera_MoveWithinMapBounds(int x,int y,int z,int glide){assert(phase==1&&!camera&&x==240&&y==-1&&z==396&&glide==1);camera=1;}
static void FieldCamera_WaitForArrival(void){assert(camera==1&&!count);}
static void FieldCamera_FollowActor(int a,int k){assert(a==ACTOR_PARTY_LEADER&&k==1&&count==7);camera=2;}
static void Event_SetMessageId(int m){assert(phase==1&&camera==1);msg=m;}
static void Event_ShowMessageAndWait(int a,int w){int speakers[]={2,1,2,0,1,2,1};assert(!w&&count<7&&msg==count&&a==speakers[count]);count++;}
static void Actor_FaceActor(int a,int b,int f){assert(a!=b&&f==8&&phase==1);if(a==ACTOR_COURTYARD_AJA&&b==ACTOR_PARTY_LEADER)assert(count==4);turns++;}
static void Actor_FaceDirection(int a,int d,int f){assert(a==ACTOR_COURTYARD_QUARTERMASTER&&d==FACING_EAST&&f==8&&count==5);turns++;}
static void Actor_ShowEmote(int a,int e,int f){assert(a==ACTOR_COURTYARD_QUARTERMASTER&&!f);assert((emotes==0&&count==2&&e==(EMOTE_IN_FRONT|EMOTE_QUESTION))||(emotes==1&&count==5&&e==(EMOTE_IN_FRONT|EMOTE_ELLIPSIS)));emotes++;}
static void Event_WaitFrames(int f){assert(f>0&&phase==1);waits++;}
static void GameFlag_Set(int f){assert(f==FLAG_WEYARD_AJA_SUPPLY_WITNESSED&&count==7&&camera==2&&!seen);seen=1;}
'''+body+'''int main(void){BabiPalace_WitnessAjaSupply();assert(phase==2&&turns==9&&waits==6&&emotes==2);return 0;}''')
