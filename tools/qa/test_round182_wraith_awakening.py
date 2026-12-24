"""One-way phase trigger and indexed sprite data for the Wraith prototype."""
from test_pass295_continuity import ROOT, run_c
from PIL import Image


def test_awakening_latches_and_raises_stats_once():
    p = ROOT/'games/tbs/src/battle/battle/boss_ai.c'
    text = p.read_text()
    start = text.index('static void BossAI_WraithAwaken(')
    code = text[start:text.index('\n}\n', start)+3]      # this one function, whatever comes after it
    run_c('''#include <assert.h>
typedef int s32;typedef unsigned short u16;
#define WRAITH_AWAKENED_BIT (1u<<10)
#define ENEMY_ID_FIRST 128
#define ENEMY_ROW_VENGEFUL_WRAITH 166
#define SE_THUNDER 7
#define BLDCNT_TGT1_ALL 63
#define BLDCNT_EFFECT_LIGHTEN 128
static u16 REG_BLDCNT=7,REG_BLDY;
struct Unit {int id,hp,hpMax,baseAttack,baseAgility;unsigned aiActionIndex;};
static int recalc,sounds,waited;
static void Unit_CalculateFar(int id){assert(id==8);recalc++;}
static void Sound_PlaySongFar(int s){assert(s==SE_THUNDER);sounds++;}
static void WaitFrames(int n){waited+=n;}
'''+code+'''
int main(void){
 struct Unit u={294,4501,9000,580,260,0x180};
 BossAI_WraithAwaken(&u,8);assert(!recalc&&!sounds&&u.baseAttack==580);
 u.hp=4500;BossAI_WraithAwaken(&u,8);
 assert(u.baseAttack==696&&u.baseAgility==325&&u.aiActionIndex==(0x180|WRAITH_AWAKENED_BIT));
 assert(recalc==1&&sounds==1&&waited==24&&REG_BLDCNT==7&&REG_BLDY==0);
 u.hp=6000;BossAI_WraithAwaken(&u,8);u.hp=3000;BossAI_WraithAwaken(&u,8);
 assert(recalc==1&&u.baseAttack==696&&u.baseAgility==325);
 u.aiActionIndex=0;u.hp=0;BossAI_WraithAwaken(&u,8);assert(recalc==1);
 u.hp=3000;u.id=295;BossAI_WraithAwaken(&u,8);assert(recalc==1);
 return 0;
}''')


def test_twelve_unique_indexed_lightning_frames():
    p=ROOT/'games/tbs/src/graphics/sprite/spr_452.png'
    im=Image.open(p)
    assert im.mode=='P' and im.size==(64,64*12)
    frames=[im.crop((0,i*64,64,(i+1)*64)) for i in range(12)]
    assert len({f.tobytes() for f in frames})==12
    assert all(set(f.getdata())=={0,7,8,15} for f in frames)
    assert all(f.getbbox()[2]-f.getbbox()[0]>=30 for f in frames)
    script=p.with_suffix('.tsv').read_text()
    assert script.count('frame ')==12 and script.strip().endswith('loop')
