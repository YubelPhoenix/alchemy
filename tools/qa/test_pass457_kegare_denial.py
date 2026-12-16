"""Campaign Kegare target selection and genuine vanilla replacement."""
import json,subprocess,re
from test_pass457_xian_aftercare import ROOT,entries,validate
from test_pass295_continuity import run_c

def test_denial_uses_eligible_mia_and_fallback():
 s=(ROOT/'games/tbs/src/battle/battle/boss_ai.c').read_text()
 helper=s[s.index('static s32 BossAI_AimAtPp('):s.index('/// Records the party place')]
 branch=s[s.index('  // Kegare tries'):s.index('  if (user->id == ENEMY_ID_FIRST + ENEMY_ROW_KEGARE) {',s.index('  // Kegare tries'))]
 run_c('''#include <assert.h>
typedef int s32;
enum{ENEMY_ID_FIRST=8,ENEMY_ROW_KEGARE_CAMPAIGN=170,ENEMY_ROW_KEGARE_MOGALL=184,ENEMY_ROW_KEGARE_ALTIN=187,ALLY_MAX=7,MIA=3,ABILITY_EFFECT_DRAIN_PP=1,ABILITY_EFFECT_SEAL=2,BOSS_AIM_STOCK=-1};
struct Unit {int id,hp,pp,psySeal;};struct AbilityDefinition {int range,effect;};static struct Unit units[129];
static struct Unit *Unit_GetFar(int i){return &units[i];}
'''+helper+'''static int choose(int userId,struct AbilityDefinition *action,const int *unitIds,int count){int i;struct Unit *user=Unit_GetFar(userId);
'''+branch+'''return BOSS_AIM_STOCK;}
int main(void){int ids[]={0,2,3};struct AbilityDefinition a={1,ABILITY_EFFECT_DRAIN_PP};units[128].id=178;units[0]=(struct Unit){0,100,20,0};units[2]=(struct Unit){2,100,180,0};units[3]=(struct Unit){3,100,50,0};assert(choose(128,&a,ids,3)==2);a.effect=ABILITY_EFFECT_SEAL;assert(choose(128,&a,ids,3)==2);units[3].psySeal=1;assert(choose(128,&a,ids,3)==1);a.effect=ABILITY_EFFECT_DRAIN_PP;assert(choose(128,&a,ids,3)==2);units[3].pp=0;assert(choose(128,&a,ids,3)==1);units[3].hp=0;units[3].pp=50;assert(choose(128,&a,ids,3)==1);assert(choose(128,&a,ids,2)==1);units[2].hp=0;assert(choose(128,&a,ids,3)==0);units[0].pp=0;assert(choose(128,&a,ids,3)==-1);a.range=3;assert(choose(128,&a,ids,3)==-1);a.range=1;a.effect=3;assert(choose(128,&a,ids,3)==-1);units[128].id=192;units[3].hp=100;units[3].pp=50;units[3].psySeal=0;a.effect=1;assert(choose(128,&a,ids,3)==2);units[128].id=195;assert(choose(128,&a,ids,3)==2);units[128].id=112;assert(choose(128,&a,ids,3)==-1);return 0;}''')

def test_order_and_original_superboss_unchanged():
 p='games/tbs/src/game/enemies.c';s=(ROOT/p).read_text();old=subprocess.check_output(['git','show','HEAD:'+p],cwd=ROOT,text=True)
 def boss(t):return t[t.index('    // Kegare, the otherworldly'):t.index('    // Kegare, the otherworldly')+t[t.index('    // Kegare, the otherworldly'):].index('    },')+6]
 assert boss(s)==boss(old)
 r=s.split('// Row 170:')[1].split('// Row 171:')[0];assert 'ACTION_STRATEGY_IN_ORDER' in r;assert '{31, 121, 32, ABILITY_ATTACK, 427, 126, 31, ABILITY_ATTACK}' in r

def test_vanilla_departure_question():
 p='games/tbs/text/en.po';old=entries(subprocess.check_output(['git','show','09c1b067e4:'+p],cwd=ROOT,text=True));new=entries((ROOT/p).read_text());ledger=json.loads((ROOT/'docs/ashfall-pass457-vanilla-revisions.json').read_text());row=next(r for r in ledger['replacements'] if r['id']=='10430');assert old['10430']==(row['context'],row['original']);assert new['10430']==(row['context'],row['revised'].replace('\n',r'\n'));validate('10430',old['10430'][1],new['10430'][1]);assert old['10430']!=new['10430']
 s=(ROOT/'games/tbs/src/scene/lalivero.c').read_text().split('static void Lalivero_WomanAsksIfLeaving(s32 actorId) {')[1].split('/// Lalivero, after Venus')[0];assert 'Event_AskYesNoWithActorAnimation' in s and 'message + 1' in s and 'message + 2' in s
