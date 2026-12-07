"""Exact-source campaign Heart pressure and dialogue checks."""
from test_pass295_continuity import ROOT, run_c
from test_pass457_xian_aftercare import entries, validate
import json,subprocess

def test_heart_pressure_slots():
    s=(ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text();code=s[s.index('  // Suhalla Heart pursues'):s.index('  if (unit->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE)',s.index('  // Suhalla Heart pursues'))]
    run_c('''#include <assert.h>
typedef int s32;
enum{ENEMY_ID_FIRST=8,ENEMY_ROW_HEART_CAMPAIGN=169,ISAAC=0,BATTLE_UNIT_LIST_END=255};
struct Unit {int id,hp,hpMax;};static struct Unit isaac;static struct {int partyUnits[5];}work,*gBattleWork=&work;
static struct Unit *Unit_GetFar(int i){assert(i==ISAAC);return &isaac;}
static int choose(struct Unit *unit,int slot,int firstPick){
'''+code+'''return slot;}
int main(void){struct Unit u={177,100,100};work.partyUnits[0]=0;work.partyUnits[1]=255;isaac.hpMax=300;
for(int hp=0;hp<=300;hp++)for(int slot=0;slot<8;slot++)for(int first=0;first<2;first++){isaac.hp=hp;assert(choose(&u,slot,first)==((hp>0&&hp<=100&&first&&(slot==5||slot==7))?2:slot));}
isaac.hp=50;work.partyUnits[0]=1;assert(choose(&u,5,1)==5);work.partyUnits[0]=0;u.id=109;assert(choose(&u,5,1)==5);u.id=173;assert(choose(&u,7,1)==7);return 0;}
''')

def test_original_dialogue():
    p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());rows={r['id']:r for r in ledger['replacements']}
    for id in ('09657','09658'):
        row=rows[id];assert old[id]==(row['context'],row['original']);assert new[id]==(row['context'],row['revised'].replace('\n',r'\n'));validate(id,old[id][1],new[id][1]);assert old[id]!=new[id]
