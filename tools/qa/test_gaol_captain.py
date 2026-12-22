"""Captain Rusk (R664): unavoidable, matched to the party, skipped by saves which have read the archive."""
import re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from test_gaol_rebuild import Floor, ROOT, SC, door
SRC = (ROOT/'games/tbs/src/game/game/party.c').read_text(); CAP = (SC/'gaol_captain.inc').read_text(); GAOL = (SC/'gaol.c').read_text()
def run(code):
    with tempfile.TemporaryDirectory() as t: Path(t, 'a.c').write_text(code); subprocess.run(['gcc', '-w', '-o', t+'/a', t+'/a.c'], check=True); return subprocess.run([t+'/a'], check=True, capture_output=True, text=True).stdout
def test_nobody_reaches_the_archive_without_meeting_him():
    f = Floor('GaolWard').strip('sWardRelease').strip('sWardBoth'); s = f.reach(*door('ward', 1)); post = f.at(0x21); assert len(post) == 6 and set(f.at(2)) <= s
    for x, z in post: f.g[z*128+x][1] = 255
    assert not set(f.at(2)) & f.reach(*door('ward', 1)); assert door('ward', 4) in post
def body(): i = SRC.index('static void Captain_MatchParty'); return SRC[i:SRC.index('\n}\n', i)+3]
def test_he_is_matched_to_the_party():
    out = run('''#include <stdio.h>
typedef int s32; struct Unit{int hpMax,def,atk,agi,level,baseAttack,baseDefense,baseAgility,baseHp,hp;}; static struct Unit P[4]; static int N; static struct {int party[4];} gSaveBlock={{0,1,2,3}};
static s32 Party_CountMembers(void){return N;} static struct Unit *Unit_Get(int i){return P+i;}
'''+body()+'''
int main(void){int T[][6]={{1,12,90,30,80,40},{3,17,150,50,140,70},{4,20,190,65,170,85},{4,34,420,150,360,150},{4,99,1700,560,850,560}};
for(int t=0;t<5;t++){N=T[t][0];for(int i=0;i<N;i++){P[i].level=T[t][1];P[i].hpMax=T[t][2];P[i].def=T[t][3];P[i].atk=T[t][4];P[i].agi=T[t][5];}
 struct Unit c={0};Captain_MatchParty(&c);int blow=(c.baseAttack-T[t][3])/2,mine=(T[t][4]-c.baseDefense)/2;printf("%d %d %d %d %d %d\\n",T[t][1],c.level,c.hp,100*blow/T[t][2],c.hp/(N*mine),c.baseAgility-T[t][5]);}return 0;}''')
    for l in out.splitlines(): lv, his, hp, share, rounds, quick = map(int, l.split()); assert his == min(lv+2, 99) and 12 <= share <= 26 and 6 <= rounds <= 10 and quick >= 0, l
def test_flags_and_old_saves():
    enter = CAP[CAP.index('static void GaolCaptain_Arrive'):]; ids = ['FLAG_GAOL_CAPTAIN_PENDING', 'FLAG_GAOL_CAPTAIN_BEATEN', 'FLAG_GAOL_ARCHIVE_READ', 'FLAG_KEEP_PARTY_POSITION']
    run('''#include <assert.h>
#include <string.h>
typedef int s32;enum{'''+','.join(ids)+''',GAOL_CAPTAIN,ACTOR_FIRST_PLACED,SPRITE_COLOR_GREY,WARRIOR_ANIMATION_DEFEATED,ANIM_STAND,MsgGaolCaptainBeaten,MsgGaolCaptainGaretAfter,MsgGaolCaptainFled};enum{GAOL_CAPTAIN_RETURN=4};
static int f[9],here,scene;static struct{int entrance,sequenceResult;}gSaveBlock;
#define GameFlag_Get(x) f[x]
#define GameFlag_Set(x) (f[x]=1)
#define GameFlag_Clear(x) (f[x]=0)
#define Actor_GetById(x) here
#define Actor_ReleaseById(x) (here=0)
#define N(...) 
#define Actor_ConfigureSpriteColor N
#define Event_Start() (scene++)
#define Event_End N
#define Import_ActorSetAnimation N
#define MapGrid_CenterOnFollowedPoint N
#define WaitFrames N
#define Event_StartScreenTransition N
#define Event_WaitTransitionFrames N
#define Event_WaitFrames N
#define CaptainSay N
#define CaptainAnswer N
#define Actor_SetSpeed N
#define Actor_WalkToAndWait N
#define FieldMessage_Show N
'''+enter+'''
int main(void){for(int p=0;p<2;p++)for(int b=0;b<2;b++)for(int a=0;a<2;a++)for(int r=0;r<3;r++)for(int e=1;e<5;e++){memset(f,0,sizeof f);f[0]=p;f[1]=b;f[2]=a;here=!b;scene=0;gSaveBlock.entrance=e;gSaveBlock.sequenceResult=r;GaolCaptain_Arrive();
 int won=p&&e==4&&r==2;assert(!f[0]&&f[1]==(b||a||won)&&here==!f[1]&&scene==(won&&!b));}return 0;}''')
    assert GAOL.count('GaolCaptain_Arrive();') == 1 and '{TRIGGER_STEP,GAOL_CAPTAIN_STEP,FLAG_GAOL_CAPTAIN_BEATEN,EVENT(GaolCaptain_Meet)}' in GAOL
