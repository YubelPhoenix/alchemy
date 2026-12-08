"""Exact-source paired commander choice and cooldown lifecycle; no solo hooks."""
from test_pass295_continuity import ROOT, run_c


def test_paired_utility_and_cooldowns():
    src=(ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text()
    enum=src[src.index('enum MysterySlot {'):src.index('/// Frames the screen stays white')]
    chooser=src[src.index('static s32 BossAI_RiftCommanderChooseSlot'):src.index('/// The Wraith fights')]
    run_c('''#include <assert.h>
typedef int s32;typedef unsigned u32;
#define STATIC_ASSERT(x) _Static_assert(x,#x)
#define BOSS_RESERVED_BITS 0xfu
#define BOSS_LAST_AIM_BITS (7u<<26)
#define MYSTERY_ENRAGED (1u<<29)
enum{ENEMY_ID_FIRST=8,ENEMY_RIFT_MYSTERY_LEADER=160,ENEMY_ROW_MYSTERY_LEADER=164,COMMAND_ENEMY_ABILITY,COMMAND_PSYNERGY,COMMAND_ATTACK};
struct Unit {int hp;u32 aiActionIndex;};struct BattleAction{int command;int parameter;};
struct BossPartyView{int buffed,pp;};static struct BossPartyView view;
static struct Unit heart,paired,solo;static int present,pairedPresent,soloPresent;
static struct Unit *BossAI_FindRow(int row){if(row==165)return present?&heart:0;if(row==152)return pairedPresent?&paired:0;assert(row==164);return soloPresent?&solo:0;}
static void BossAI_ViewParty(struct BossPartyView *v){*v=view;}
static int BossAI_RequestSlot(struct Unit *u,struct BattleAction*r){return r->parameter;}
static u32 BossAI_RememberAim(u32 m,struct BattleAction*r){return m;}
'''+enum+chooser+'''
int main(void){
 for(int has=0;has<2;has++)for(int alive=0;alive<2;alive++)for(int buff=0;buff<=4;buff++)for(int pp=0;pp<32;pp+=8)for(int v=0;v<4;v++)for(int g=0;g<4;g++)for(int slot=0;slot<8;slot++)for(int first=0;first<2;first++){
  present=has;heart.hp=alive?100:0;view.buffed=buff;view.pp=pp;paired.aiActionIndex=(v<<6)|(g<<4)|0x80000003u;
  u32 prev=paired.aiActionIndex;
  int expected=!first?7:has&&alive&&buff>=2&&!v?2:slot==2&&(!buff||v)?7:slot==4&&(pp<16||g)?7:slot;
  assert(BossAI_RiftCommanderChooseSlot(&paired,slot,first)==expected);assert(paired.aiActionIndex==prev);
 }
 pairedPresent=soloPresent=1;paired.aiActionIndex=0x80000003u;solo.aiActionIndex=0x80000003u;
 struct BattleAction action={COMMAND_ENEMY_ABILITY,MYSTERY_P_VORTEX};BossAI_MysteryNoteTurn(&paired,&action);
 assert(paired.aiActionIndex==(0x80000003u|(2u<<6)));assert(solo.aiActionIndex==0x80000003u);
 action.parameter=MYSTERY_GLEPNIR;BossAI_MysteryNoteTurn(&paired,&action);
 assert(paired.aiActionIndex==(0x80000003u|(2u<<6)|(3u<<4)));
 BossAI_MysteryBeginRound();assert(paired.aiActionIndex==(0x80000003u|(1u<<6)|(2u<<4)));
 BossAI_MysteryBeginRound();assert(paired.aiActionIndex==(0x80000003u|(1u<<4)));
 BossAI_MysteryBeginRound();assert(paired.aiActionIndex==0x80000003u);assert(solo.aiActionIndex==0x80000003u);return 0;}
''')


def test_dispatch_and_formation_scope():
    s=(ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text()
    assert 'if (unit->id == ENEMY_RIFT_MYSTERY_LEADER)\n    return BossAI_RiftCommanderChooseSlot(unit, slot, firstPick);' in s
    assert 'else if (IS_MYSTERY_SOLO_ID(unit->id) || unit->id == ENEMY_RIFT_MYSTERY_LEADER)' in s
    assert 'if (result != 0 || request->unitId == BATTLE_UNIT_LIST_END)\n    return;' in s
    assert 'if (user->id == ENEMY_RIFT_MYSTERY_LEADER && userId > ALLY_MAX &&\n      action->effect == ABILITY_EFFECT_DRAIN_PP)' in s
    e=(ROOT/'games/tbs/src/game/enemies.c').read_text()
    assert 'ABILITY_GOTTERKANONE, ABILITY_P_STORM_SUMMON, ABILITY_P_VORTEX, ABILITY_PERFECTI_EXPLOSION, ABILITY_GLEPNIR, ABILITY_EX_GOTTERKANONE, ABILITY_STERNBRECHER, ABILITY_RANSNETZ' in e
