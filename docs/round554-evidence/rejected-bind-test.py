"""Exact-source campaign Kegare recovery-window rule; no shared allocation."""
from test_pass295_continuity import ROOT, run_c


def test_late_bind_only_for_live_unsealed_mia():
    s = (ROOT / 'games/tbs/src/battle/battle/boss_ai.c').read_text()
    enum = s[s.index('enum KegareCampaignSlot'):s.index("/// A boss's pick of a place")]
    branch = s[s.index('  // Campaign Kegare denies'):s.index('  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE)\n    return BossAI_KegareChooseSlot')]
    run_c('''#include <assert.h>
typedef int s32;
enum {ENEMY_ID_FIRST=8, ENEMY_ROW_KEGARE_CAMPAIGN=170, MIA=3, BATTLE_UNIT_LIST_END=255};
struct Unit {int id,hp,pp,psySeal;};
static struct Unit mia;
static struct Unit *Unit_GetFar(int i){assert(i==MIA);return &mia;}
struct Work {int partyUnits[5];}; static struct Work work={{0,1,2,3,255}};
static struct Work *gBattleWork=&work;
'''+enum+'''static int choose(int row,int slot,int firstPick){
 struct Unit enemy={.id=row+8},*unit=&enemy;
'''+branch+'''return slot;}
int main(void){
 for(int row=0;row<243;row++)for(int slot=0;slot<8;slot++)
 for(int first=0;first<2;first++)for(int hp=0;hp<2;hp++)
 for(int pp=0;pp<2;pp++)for(int seal=0;seal<2;seal++){
  mia=(struct Unit){.hp=hp,.pp=pp,.psySeal=seal};
  assert(choose(row,slot,first)==((row==170&&slot==6&&first&&hp&&pp&&!seal)?1:slot));
 }
 mia=(struct Unit){.hp=1,.pp=1};work.partyUnits[3]=255;
 assert(choose(170,6,1)==6);return 0;
}''')
