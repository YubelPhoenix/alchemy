"""Compile the actual sequence return handler; preserve both Survey reward gates."""
from pathlib import Path
import re, subprocess, tempfile, unittest
ROOT = Path(__file__).resolve().parents[2]

class SurveyDefeat(unittest.TestCase):
    def test_return_handler_clears_pending_on_defeat_without_granting_rewards(self):
        source = (ROOT / 'games/tbs/src/overworld/overworld/sequence_manager.c').read_text()
        code = 'void Scene_ReturnFromSequence(s32 result) {' + source.split('void Scene_ReturnFromSequence(s32 result) {', 1)[1].split('/// Returns the area', 1)[0]
        flag_names = sorted(set(re.findall(r'FLAG_[A-Z0-9_]+', code)) | {
            'FLAG_SURVEY_GOLEM_PENDING', 'FLAG_SURVEY_GOLEM_BEATEN', 'FLAG_SURVEY_GOLEM_CHEST',
            'FLAG_SURVEY_ALCOVE_PENDING', 'FLAG_SURVEY_ALCOVE_CLEARED', 'FLAG_SURVEY_ALCOVE_REWARD', 'FLAG_SURVEY_ALCOVE_BOOTS',
            'FLAG_OSSUARY_GUARDIAN_CLEARED', 'FLAG_OSSUARY_GUARDIAN_REWARD', 'FLAG_WEYARD_ALTIN_SUPPLY_PENDING',
            'FLAG_WEYARD_ALTIN_SUPPLY_CLEARED', 'FLAG_WEYARD_ALTIN_SUPPLY_FILED'})
        pre = '''#include <assert.h>
#include <string.h>
typedef int s32;
enum{GARET,IVAN,MIA};
''' + 'enum{' + ','.join(flag_names) + ',FLAG_COUNT};\n' + '''
static int flags[FLAG_COUNT];
static int GameFlag_GetFar(int f){return flags[f];}
static void GameFlag_ClearFar(int f){flags[f]=0;}
static void GameFlag_SetFar(int f){flags[f]=1;}
struct Unit {int hp,hpMax,pp,ppMax;};
static struct Unit units[8];
static struct Unit *Unit_GetFar(int i){return &units[i];}
static void Unit_UpdateGauges(struct Unit *u){(void)u;}
static void Party_AddMember(int i){(void)i;}
static struct { int sceneId, entrance, sequenceResult, leaderActorId, restartScene, restartEntrance, defeatScene, defeatEntrance, returnScene, returnEntrance, afterBattleScene, afterBattleEntrance; } gSaveBlock;
'''
        tests = '''
int main(void){
  int result, old_golem, old_alcove, pending;
  for (result=-1;result<=3;result++) for(old_golem=0;old_golem<2;old_golem++) for(old_alcove=0;old_alcove<2;old_alcove++) for(pending=0;pending<4;pending++){
    memset(flags,0,sizeof(flags)); memset(units,0,sizeof(units));
    flags[FLAG_SURVEY_GOLEM_PENDING]=pending&1;
    flags[FLAG_SURVEY_ALCOVE_PENDING]=(pending>>1)&1;
    flags[FLAG_SURVEY_GOLEM_BEATEN]=old_golem;
    flags[FLAG_SURVEY_GOLEM_CHEST]=old_golem;
    flags[FLAG_SURVEY_ALCOVE_CLEARED]=old_alcove;
    flags[FLAG_SURVEY_ALCOVE_REWARD]=old_alcove;
    flags[FLAG_SURVEY_ALCOVE_BOOTS]=old_alcove;
    flags[FLAG_OSSUARY_GUARDIAN_PENDING]=pending&1;
    flags[FLAG_OSSUARY_GUARDIAN_CLEARED]=old_golem;
    flags[FLAG_OSSUARY_GUARDIAN_REWARD]=old_golem;
    flags[FLAG_WEYARD_ALTIN_SUPPLY_FIGHT]=(pending>>1)&1;
    flags[FLAG_WEYARD_ALTIN_SUPPLY_PENDING]=!old_alcove;
    flags[FLAG_WEYARD_ALTIN_SUPPLY_CLEARED]=old_alcove;
    flags[FLAG_WEYARD_ALTIN_SUPPLY_FILED]=old_alcove;
    gSaveBlock.leaderActorId=0;gSaveBlock.restartScene=18;gSaveBlock.restartEntrance=2;
    gSaveBlock.defeatScene=-1;gSaveBlock.defeatEntrance=-1;
    gSaveBlock.afterBattleScene=225;gSaveBlock.afterBattleEntrance=3;
    Scene_ReturnFromSequence(result);
    assert(gSaveBlock.sequenceResult==result);
    if(result==-1){assert(!flags[FLAG_SURVEY_GOLEM_PENDING]);assert(!flags[FLAG_SURVEY_ALCOVE_PENDING]);assert(gSaveBlock.sceneId==18&&gSaveBlock.entrance==2&&units[0].hp==1);}
    else{assert(flags[FLAG_SURVEY_GOLEM_PENDING]==(pending&1));assert(flags[FLAG_SURVEY_ALCOVE_PENDING]==((pending>>1)&1));assert(gSaveBlock.sceneId==225&&gSaveBlock.entrance==3);}
    assert(flags[FLAG_OSSUARY_GUARDIAN_PENDING]==(result==-1?0:pending&1));
    assert(flags[FLAG_WEYARD_ALTIN_SUPPLY_FIGHT]==(result==-1?0:(pending>>1)&1));
    assert(flags[FLAG_OSSUARY_GUARDIAN_CLEARED]==old_golem&&flags[FLAG_OSSUARY_GUARDIAN_REWARD]==old_golem);
    assert(flags[FLAG_WEYARD_ALTIN_SUPPLY_PENDING]==!old_alcove&&flags[FLAG_WEYARD_ALTIN_SUPPLY_CLEARED]==old_alcove&&flags[FLAG_WEYARD_ALTIN_SUPPLY_FILED]==old_alcove);
    assert(flags[FLAG_SURVEY_GOLEM_BEATEN]==old_golem&&flags[FLAG_SURVEY_GOLEM_CHEST]==old_golem);
    assert(flags[FLAG_SURVEY_ALCOVE_CLEARED]==old_alcove&&flags[FLAG_SURVEY_ALCOVE_REWARD]==old_alcove&&flags[FLAG_SURVEY_ALCOVE_BOOTS]==old_alcove);
  }
  return 0;
}
'''
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/'return.c'; exe=Path(d)/'return';src.write_text(pre+code+tests)
            subprocess.run(['cc','-std=c99','-Wall','-Werror',str(src),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)

if __name__ == '__main__': unittest.main()
