"""Exact-source optional interaction and local chapel art regression."""
from pathlib import Path
import sys, subprocess
from test_pass295_continuity import ROOT, run_c
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
import assetforge
BASE='5a0bae0e31'

def test_approach_choice_owns_event_and_never_requests_on_refusal():
    p=ROOT/'games/tbs/src/scene/umbral_rift.c'; text=p.read_text(); f=text.split('static void UmbralRift_ChallengeAtropos(void) {',1)[1]; code=f[:f.index('  UmbralRift_AtroposSay(MsgDarkAtroposIntro001')]
    run_c('''#include <assert.h>
typedef short s16;
enum{FLAG_DARK_ATROPOS_BEATEN,FLAG_DARK_ATROPOS_PENDING,FLAG_LINK_BATTLE,ACTOR_SYSTEM_MAP=0,ACTOR_PARTY_LEADER=0,MsgRiftAtroposApproachChoice=12965};
static int flags[3],started,ended,choice,asks,passed,msg;
static struct{int encounter,mode;}field,*gFieldWork=&field;
static int GameFlag_Get(int f){return flags[f];}
static void Event_Start(void){started++;}
static void Event_End(void){ended++;}
static void Event_SetMessageId(int m){msg=m;}
static void Event_OpenMessage(int a,int b){assert(a==0&&b==0&&msg==12965);}
static int Event_AskYesNoWithActorAnimation(int a,int b){asks++;return choice;}
static void test(void){'''+code+'''(void)oldSpecial;(void)oldMusic;passed++;}
int main(void){for(int blocked=0;blocked<6;blocked++)for(choice=0;choice<2;choice++){started=ended=asks=passed=0;flags[0]=blocked==1;flags[1]=blocked==2;flags[2]=blocked==3;field.encounter=blocked==4;field.mode=blocked==5;test();assert(started==(!blocked));assert(asks==(!blocked));assert(ended==(!blocked&&choice));assert(passed==(!blocked&&!choice));}return 0;}''')
    original=subprocess.check_output(['git','show',BASE+':games/tbs/src/scene/umbral_rift.c'],cwd=ROOT,text=True)
    # Only the existing encounter body is protected by this comparison, not every subsequent function.
    marker='  UmbralRift_AtroposSay(MsgDarkAtroposIntro001'
    assert f[f.index(marker):].split('\n}',1)[0]==original[original.index(marker):].split('\n}',1)[0]

def test_chapel_preserves_walkable_and_trigger_cells_and_native_art():
    p='games/tbs/src/map/map_harmel_chapel/map.txt';before=mapfab.viewer.grid(subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True))[1];s=mapfab.Source.get('map_harmel_chapel');after=s.d['cells']; assert len(before)==len(after)
    assert all(b[1] in (0,1) if a[1] in (0,1) else True for a,b in zip(before,after))
    assert all(a==b if a[1] not in (0,255) else True for a,b in zip(before,after))
    assert sum(a!=b for a,b in zip(before,after))==22
    assert assetforge._connected({(x,y) for x in range(s.W) for y in range(s.H) if s.cell(0,x,y)[1] in (0,1)})
    for x,sx in [(3,3),(4,4),(11,3),(12,4)]:
        for li in range(3):assert s.cell(li,x,16)==s.cell(li,sx,7)
    for p in ('games/tbs/src/scene/editor_exporttrial_tables.h','games/tbs/src/map/map_harmel_chapel/map.s','games/tbs/src/map/map_harmel_chapel/metatiles.tsv'):
        assert (ROOT/p).read_text()==subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
