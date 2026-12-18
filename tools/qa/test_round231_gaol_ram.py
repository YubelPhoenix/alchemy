"""Round231: only the lower infirmary ram's native sprite may change."""
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]
BASE='2d433f1261d93844712db074dfa720cdb19702f1'
PATH='games/tbs/src/scene/gaol_service_lower.inc'
OLD='{SPRITE_STONE_PILLAR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(216),0,PIXELS(120),FACING_SOUTH,TALK_FACING_KEEP,0}'
NEW=OLD.replace('SPRITE_STONE_PILLAR','SPRITE_SPIRAL_PILLAR')
def test_exact_local_sprite_replacement():
    before=subprocess.check_output(['git','show',f'{BASE}:{PATH}'],cwd=ROOT,text=True)
    after=(ROOT/PATH).read_text()
    assert before.count(OLD)==1 and after.count(NEW)==1
    assert after==before.replace(OLD,NEW)
