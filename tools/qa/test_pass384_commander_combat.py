"""Exact-source regression of commander solo survival and action economy.
Not a native battle or a balance certification.
"""
import unittest
from test_pass295_continuity import ROOT,run_c

class CommanderCombat(unittest.TestCase):
 def test_solo_survival_scope(self):
  s=(ROOT/'games/tbs/src/battle/party_join.c').read_text();i=s.index('s32 PartyJoin_ClampDamage(');code=s[i:s.index('\n}',i)+2]
  i=s.index('s32 PartyJoin_ActionCount(');count=s[i:s.index('\n}',i)+2]
  run_c('''#include <assert.h>
typedef int s32;
#define PARTY_JOIN_ENABLED 1
enum{ALLY_MAX=3,JOIN_ALONE=0,JOIN_MIA,JOIN_GARET,JOIN_IVAN,BRINK_STRIKING=2,ENEMY_ID_FIRST=8,ENEMY_ROW_MYSTERY_CAMPAIGN=171,ENEMY_ROW_WISE_ONE=190};
struct Unit {int id,actionsPerRound,hpMax;};
static struct Unit hero={0,1,600};static struct Unit *Unit_GetFar(int id){(void)id;return &hero;}
struct BattleWork {int isLink,joinStage,joinBrink,joinEdge;};
static struct BattleWork state,*gBattleWork=&state;
static int mystery;
static int PartyJoin_FindMystery(void){return mystery;}
'''+code+'\n'+count+'''
int main(void){
 struct Unit leader={179,1},other={160,1};
 for(int link=0;link<2;link++)for(int stage=0;stage<4;stage++)for(int exists=0;exists<2;exists++)for(int target=-1;target<6;target++){
  state.isLink=link;state.joinStage=stage;state.joinBrink=0;state.joinEdge=0;mystery=exists?4:-1;
  int protected=!link&&stage==JOIN_ALONE&&exists&&target>=0&&target<=ALLY_MAX;
  int hers=!link&&exists&&target>=0&&target<=ALLY_MAX; /* halved, and never above a third of his full HP (the author, 24 December 2026) */
  assert(PartyJoin_ClampDamage(target,100,30)==(hers?15:30));assert(state.joinEdge==0);
  assert(PartyJoin_ClampDamage(target,600,1000)==(hers?200:1000));
  assert(PartyJoin_ClampDamage(target,100,300)==(protected?99:hers?150:300));assert(state.joinEdge==protected);
 }
 state.isLink=0;state.joinBrink=BRINK_STRIKING;state.joinStage=JOIN_ALONE;mystery=4;
 assert(PartyJoin_ClampDamage(0,100,1)==99);assert(PartyJoin_ClampDamage(4,100,1)==1);
 for(int stage=0;stage<4;stage++){state.joinStage=stage;assert(PartyJoin_ActionCount(&leader)==(stage==JOIN_IVAN?2:1));assert(PartyJoin_ActionCount(&other)==1);}
 struct Unit wiseOne={8+190,1};for(int stage=0;stage<4;stage++){state.joinStage=stage;assert(PartyJoin_ActionCount(&wiseOne)==1);}
 return 0;
}
''')
