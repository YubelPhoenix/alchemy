"""R499: exact presentation-only delta and both actor separation choices."""
from round_source_scope import ROOT, at, function
from test_pass295_continuity import run_c

BASE='6dd0444d3cccf489be1ee03817bfe20bcc83bdce'
P='games/tbs/src/scene/suhalla_desert.c'

def test_original_branches_preserved():
    old=at(BASE,P); new=(ROOT/P).read_text()
    for name in ('SuhallaDesert_TalkToHeart','SuhallaDesert_HeartAftermath'):
        f=function(new,name)
        assert 'SPEAKER_WINDOW_BOTTOM_BAND' in f
        assert f.count('SuhallaDesert_FrameHeartDuel();')==1
        f=f.replace(' | SPEAKER_WINDOW_BOTTOM_BAND','').replace('SuhallaDesert_HeartSays(SPEAKER_WINDOW_BOTTOM_BAND)','SuhallaDesert_HeartSays()')
        if name.endswith('TalkToHeart'):
            f=f.replace('  SuhallaDesert_FrameHeartDuel();','  Actor_FaceActor(ACTOR_DESERT_HEART, ACTOR_PARTY_LEADER, 0);').replace('    Actor_WalkToAndWait(ACTOR_DESERT_HEART, HEART_X, HEART_Z);\n','')
        else:
            f=f.replace('  SuhallaDesert_FrameHeartDuel();\n','')
        assert f==function(old,name)
    assert function(new,'SuhallaDesert_HeartRoadContact').replace('SuhallaDesert_HeartSays(0)','SuhallaDesert_HeartSays()')==function(old,'SuhallaDesert_HeartRoadContact')
    for name in ('SuhallaDesert_SetupHeart','SuhallaDesert_JezeraHeartExchange'):
        assert function(new,name)==function(old,name)
    assert (ROOT/'games/tbs/text/en.po').read_text()==at(BASE,'games/tbs/text/en.po')

def test_exact_side_stage():
    src=function((ROOT/P).read_text(),'SuhallaDesert_FrameHeartDuel')
    run_c('''#include <assert.h>
typedef int s32;
#define PIXELS(x) ((x)*65536)
enum {ACTOR_PARTY_LEADER=0,ACTOR_DESERT_HEART=16,HEART_X=424,HEART_Z=1176};
static struct {struct {int fixed;} x;} leader;
static int x,z,steps,faces;
static void *dummy;
static __typeof__(leader)* Actor_GetById(int a){assert(!a);return &leader;}
static void Actor_SetSpeed(int a,int v,int acc){assert(a==16&&v==PIXELS(1)&&acc==PIXELS(1)/2);}
static void Actor_WalkToAndWait(int a,int xx,int zz){assert(a==16);x=xx;z=zz;steps++;}
static void Actor_FaceActor(int a,int b,int wait){assert(!wait&&((a==0&&b==16)||(a==16&&b==0)));faces++;}
'''.replace('static void *dummy;\n','')+src+'''
int main(void){for(int i=390;i<=458;i++){leader.x.fixed=PIXELS(i);steps=faces=0;SuhallaDesert_FrameHeartDuel();assert(x==(i<=424?456:392)&&z==1176&&steps==1&&faces==2);}return 0;}
''')
