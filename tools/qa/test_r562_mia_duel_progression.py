"""R562 temporary solo Menardi level floor: actual source helpers in a host harness."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
BATTLE = ROOT / 'games/tbs/src/battle/battle/encounter.c'
AERIE = ROOT / 'games/tbs/src/scene/mercury_lighthouse_aerie.c'


def test_temporary_growth_restores_exact_progression_and_preserves_consumption(tmp_path):
    text = BATTLE.read_text()
    helpers = text[text.index('#define FORMATION_MERCURY_MENARDI_SOLO'):text.index('\ns32 Battle_Run')]
    source = r'''
#include <stdint.h>
#include <assert.h>
typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
typedef int16_t s16; typedef int32_t s32;
enum { MIA=3, BATTLE_TYPE_SCRIPTED=2, FLAG_LINK_BATTLE=1 };
struct Unit { u32 experience; s16 baseHp, basePp; u16 baseAttack, baseDefense, baseAgility;
 u8 level, baseLuck, baseActionCount, baseHpRegen, basePpRegen;
 int inventory, hp, pp, djinn, ability; };
static struct Unit mia;
static struct { int battleType; int party[8]; } gSaveBlock;
static int link, count=1, refreshes, calculates, boosts;
static int GameFlag_GetFar(int f) { return link; }
static int Party_CountMembersFar(void) { return count; }
static struct Unit *Unit_GetFar(int id) { assert(id==MIA); return &mia; }
static void Unit_LevelUpToFar(int id,int level) {
 assert(id==MIA); boosts++; mia.level=level; mia.experience=50000;
 mia.baseHp=500; mia.basePp=100; mia.baseAttack=200; mia.baseDefense=150;
 mia.baseAgility=100; mia.baseLuck=7; mia.baseActionCount=1;
 mia.baseHpRegen=0; mia.basePpRegen=0; mia.ability=24;
}
static void Party_RestoreHpPpFar(int cure) { mia.hp=500; mia.pp=100; }
static void Unit_RefreshPsynergyFar(int id) { assert(id==MIA); refreshes++; mia.ability=mia.level; }
static void Unit_CalculateFar(int id) { assert(id==MIA); calculates++; }
''' + helpers + r'''
int main(void) {
 struct MiaDuelProgression saved;
 gSaveBlock.battleType=BATTLE_TYPE_SCRIPTED; gSaveBlock.party[0]=MIA;
 for(int level=1; level<24; level++) {
  mia=(struct Unit){1234,95,40,33,22,19,level,4,1,2,3,5,70,30,2,level};
  assert(MiaDuel_Begin(382,&saved)); assert(mia.level==24 && mia.ability==24);
  mia.inventory=4; mia.djinn=1; mia.hp=0; mia.pp=9;
  MiaDuel_Restore(&saved);
  assert(mia.level==level && mia.experience==1234 && mia.baseHp==95 && mia.basePp==40);
  assert(mia.baseAttack==33 && mia.baseDefense==22 && mia.baseAgility==19 && mia.baseLuck==4);
  assert(mia.baseActionCount==1 && mia.baseHpRegen==2 && mia.basePpRegen==3);
  assert(mia.inventory==4 && mia.djinn==1 && mia.hp==0 && mia.pp==9 && mia.ability==level);
  mia.experience+=200; assert(mia.experience==1434);
 }
 assert(boosts==23 && refreshes==23 && calculates==23);
 mia.level=12;
 assert(!MiaDuel_Begin(381,&saved)); assert(!MiaDuel_Begin(383,&saved));
 count=4; assert(!MiaDuel_Begin(382,&saved)); count=1;
 link=1; assert(!MiaDuel_Begin(382,&saved)); link=0;
 gSaveBlock.party[0]=0; assert(!MiaDuel_Begin(382,&saved)); gSaveBlock.party[0]=MIA;
 gSaveBlock.battleType=0; assert(!MiaDuel_Begin(382,&saved)); gSaveBlock.battleType=BATTLE_TYPE_SCRIPTED;
 mia.level=24; assert(!MiaDuel_Begin(382,&saved)); mia.level=30; assert(!MiaDuel_Begin(382,&saved));
 assert(mia.level==30 && boosts==23);
 return 0;
}
'''
    f=tmp_path/'harness.c'; f.write_text(source)
    executable=tmp_path/'harness'
    subprocess.run(['cc','-std=c99','-O2',str(f),'-o',str(executable)],check=True)
    subprocess.run([str(executable)],check=True)


def test_victory_and_all_other_returns_restore_before_persistent_use():
    text=BATTLE.read_text()
    assert 'Unit_LevelUpTo(MIA' not in AERIE.read_text()
    assert text.index('MiaDuel_Begin(enemyGroup') < text.index('BattleUnit_Collect();')
    win=text.split('\nwon:',1)[1].split('\naborted:',1)[0]
    assert win.index('MiaDuel_Restore(&miaProgression)') < win.index('miaBoosted = 0;') < win.index('Battle_AwardSpoils();')
    tail=text.split('\nfinished:',1)[1].split('\n  return result;',1)[0]
    assert 'if (miaBoosted)\n    MiaDuel_Restore(&miaProgression);' in tail
    assert tail.index('MiaDuel_Restore') < tail.index('BattleParty_ResetActiveRuntimeFields')
