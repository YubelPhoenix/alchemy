"""Round223: author requires Heart's concealed overworld palette on arrival."""
import subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
BASE = 'd1df95cc624200af426fc5b16419ea790ba3b0a3'
CHECKPOINT = '78ceca02b4'
REL = 'games/tbs/src/scene/survey_excavation_scene.inc'
OLD = 'void SurveyExcavation_Init(void){SurveyWinch_Initialize(&sSurveyWinch);}'
NEW = '''void SurveyExcavation_Init(void){
 SurveyWinch_Initialize(&sSurveyWinch);
 /* Heart is concealed from the first visible frame, not only on departure. */
 if (SurveyExcavation_SarahHeartAvailable() && Actor_GetById(SURVEY_ACTOR_HEART))
  Actor_ConfigureSpriteColor(SURVEY_ACTOR_HEART, SPRITE_COLOR_BLACK);
}'''
def test_exact_scene_scope():
    previous = subprocess.check_output(['git', 'show', BASE + ':' + REL], cwd=ROOT, text=True)
    assert previous.count(OLD) == 1
    assert subprocess.check_output(['git','show',CHECKPOINT+':'+REL],cwd=ROOT,text=True) == previous.replace(OLD, NEW)

def test_other_runtime_paths_unchanged():
    paths = subprocess.check_output(['git', 'diff', '--name-only', BASE, CHECKPOINT, '--', 'games'], cwd=ROOT, text=True).splitlines()
    assert paths == [REL]
