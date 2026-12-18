"""Round156: Eventforge integration, map corridor and immutable surrounding source."""
from round_anchor import anchored
import json,sys,subprocess,re
from pathlib import Path
from test_pass295_continuity import ROOT,section,run_c
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/scene'),str(ROOT/'tools/ashfall_devkit/map_factory')]
import eventforge,mapfab
SCENE='games/tbs/src/scene/umbral_rift.c'
BASE='3b30ac3c0153d715acfd2ef500924dbc629a6ac4'
START='static void UmbralRift_Aftermath(void) {'
END='/// ??? remains a silhouette'

def split(text):
 a=text.index(START);b=text.index(END,a);return text[:a],text[a:b],text[b:]

@anchored("dc55994a48a8d8751ce03ed22602c55cdba7c54a")
def test_scope_and_dialogue_order():
 old=subprocess.check_output(['git','show',BASE+':'+SCENE],cwd=ROOT,text=True)
 a,b,c=split(old);x,y,z=split((ROOT/SCENE).read_text());assert (a,c)==(x,z)
 calls=lambda s:re.findall(r'UmbralRift_Say\(\w+, \w+\);',s)
 assert calls(b)==calls(y)
 lifecycle=lambda s:re.findall(r'(?:GameFlag_(?:Set|Clear)|Event_Start|Event_End|Actor_ConfigureSpriteColor|FieldCamera_FollowActor|UmbralRift_FlickerOut)\([^;]*\);',s)
 assert lifecycle(b)==lifecycle(y)
 assert (ROOT/'games/tbs/text/en.po').read_bytes()==subprocess.check_output(['git','show',BASE+':games/tbs/text/en.po'],cwd=ROOT)

def test_generated_segments_and_walk_corridor():
 _,body,_=split((ROOT/SCENE).read_text())
 files=sorted((ROOT/'docs/rift-redevelopment').glob('throne-round156-*-beats.json'));assert len(files)==6
 s=mapfab.Source.get('map_180');walkable=eventforge.map_walkable('Field_Map180')
 assert all(s.cell(0,x//16,152//16)[1:]==(0,0) and walkable(x,152) for x in range(360,377))
 # 32px minimum horizontal separation from the normal victory-return leader.
 assert 360-328==32
 for p in files:
  ev=json.loads(p.read_text());assert not eventforge.check(ev,walkable=walkable)
  generated=eventforge.to_c(ev).split('  Event_Start();\n')[1].split('  Event_End();')[0]
  assert any(''.join(' '*n+l+'\n' for l in generated.splitlines()) in body for n in (0,2,4)),p
 assert '328, 0, 144,\n     FACING_NORTH' in (ROOT/SCENE).read_text()

def test_apology_response_physical_order():
 code=section('umbral_rift.c','  // Eventforge: Heart addresses her commander','  UmbralRift_Say(MsgDarkRiftPost018, ACTOR_IVAN);')
 run_c('''#include <assert.h>
enum{ACTOR_RIFT_HEART,ACTOR_RIFT_MYSTERY,FACING_SOUTH,MsgDarkRiftPost005,MsgDarkRiftPost006,MsgDarkRiftPost007};
static int n;
static void Actor_FaceActor(int a,int b,int f){assert(a==ACTOR_RIFT_HEART&&b==ACTOR_RIFT_MYSTERY&&f==8&&(n==0||n==6));n++;}
static void Event_WaitFrames(int f){assert((n==1&&f==12)||(n==5&&f==20));n++;}
static void Actor_FaceDirection(int a,int d,int f){assert(a==ACTOR_RIFT_HEART&&d==FACING_SOUTH&&f==8&&n==4);n++;}
static void UmbralRift_Say(int m,int a){assert((n==2&&m==MsgDarkRiftPost005&&a==ACTOR_RIFT_HEART)||(n==3&&m==MsgDarkRiftPost006&&a==ACTOR_RIFT_MYSTERY)||(n==7&&m==MsgDarkRiftPost007&&a==ACTOR_RIFT_HEART));n++;}
int main(void){
'''+code+'''assert(n==8);return 0;}''')
