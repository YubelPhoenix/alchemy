"""Round332: local counterweight retry and exact ownership scope."""
import pytest
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]
BASE='db5543860fe86855f06cb5049736076321c755de'
SCENE='games/tbs/src/scene/gaol_service_lower.inc'
TEXT='games/tbs/text/en.po'
def old(path):
    return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
def test_only_counterweight_function_changed():
    before=old(SCENE); after=(ROOT/SCENE).read_text()
    prefix='static void GaolService_WeightMoved(void) {'; suffix='static void GaolService_Cabinet(void) {'
    assert before.split(prefix)[0]==after.split(prefix)[0]
    assert before.split(suffix)[1]==after.split(suffix)[1]
    assert 'Actor_SetPositionAndReset(GAOL_WEIGHT_ACTOR,312,392);' in after.split(prefix)[1].split(suffix)[0]
@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_existing_intermediate_and_goal_preserved():
    body=(ROOT/SCENE).read_text().split('static void GaolService_WeightMoved(void) {')[1].split('static void GaolService_Cabinet(void) {')[0]
    assert 'if (!p || GameFlag_Get(FLAG_GAOL_SERVICE_WEIGHT)) return;' in body
    assert 'p->x.part.pixel/16==21 && p->z.part.pixel/16==24' in body
    assert 'p->x.part.pixel/16!=20 || p->z.part.pixel/16!=24' in body
    assert body.count('GameFlag_Set(FLAG_GAOL_SERVICE_WEIGHT)')==1
    assert body.index('GameFlag_Set(FLAG_GAOL_SERVICE_WEIGHT)')<body.index('} else if')
def test_only_local_hint_changed():
    before=old(TEXT); after=(ROOT/TEXT).read_text()
    a=r'The storage gate has a\nstone counterweight.\nMove it onto the grate.'; b=r'The track runs east.\nMove the weight twice\nonto the grate.'
    assert before.count(a)==1 and after==before.replace(a,b)
    assert all(len(line)<=27 for line in b.split(r'\n'))
def test_shared_scene_unchanged():
    assert (ROOT/'games/tbs/src/scene/gaol.c').read_text()==old('games/tbs/src/scene/gaol.c')
