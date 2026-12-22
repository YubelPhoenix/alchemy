"""R345: add a rescue-gated eastern shortcut; old map and shared scene preserved."""
import pytest
from pathlib import Path
import subprocess
ROOT=Path(__file__).resolve().parents[2]
BASE='8b734174b9f0874ad90d230671b54257c9385f8d'
MAP='games/tbs/src/map/fab_gaol_service_lower/map.txt'
SCENE='games/tbs/src/scene/gaol_service_lower.inc'
SHARED='games/tbs/src/scene/gaol.c'
TEXT='games/tbs/text/en.po'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def current(p):return (ROOT/p).read_text()
def rows(text):return [r.split() for r in text.splitlines()[1:]]
def test_old_walkable_cells_and_immutable_donors_preserved():
    a,b=rows(old(MAP)),rows(current(MAP))
    for y in range(32):
        for x in range(36):
            if int(a[y][x].split(':')[1],16)==0:
                for ox,oy in ((0,0),(36,0),(0,32)):assert a[y+oy][x+ox]==b[y+oy][x+ox]
    assert a[32][36:48]==b[32][36:48]
    assert a[13][22:24]==b[13][22:24]
    assert a[13][58:60]==b[13][58:60]
    assert a[45][22:24]==b[45][22:24]
def test_new_gate_is_solid_and_donor_open():
    b=rows(current(MAP));assert all(int(c.split(':')[1],16)==255 for c in b[12][28:30]);assert all(int(c.split(':')[1],16)==0 for c in b[32][48:50])
    assert sum(int(c.split(':')[1],16)==0 for r in b[:32] for c in r[:36])-sum(int(c.split(':')[1],16)==0 for r in rows(old(MAP))[:32] for c in r[:36])==85
    assert b[17][30]==b[18][6]
@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_rescue_prerequisite_and_wrong_cast_reset():
    body=current(SCENE).split('static void GaolService_EastSupport(void) {')[1].split('static void GaolService_EastHint(void) {')[0]
    assert 'GameFlag_Get(FLAG_GAOL_INFIRMARY_ESCORTED) && p->x.part.pixel/16==30 && p->z.part.pixel/16==17' in body
    assert body.count('GameFlag_Set(FLAG_GAOL_EAST_SHORTCUT)')==1
    assert 'Actor_SetPositionAndReset(GAOL_EAST_SUPPORT_ACTOR,472,280)' in body
    assert 'if (!p || GameFlag_Get(FLAG_GAOL_EAST_SHORTCUT)) return;' in body
def test_shared_scene_ownership():
    assert current(SHARED).replace(' if(GAOL_IS(GaolServiceLower)&&GameFlag_Get(FLAG_GAOL_EAST_SHORTCUT))GaolService_OpenEastShortcut();\n','')==old(SHARED)
    assert current(TEXT).startswith(old(TEXT))
def test_old_counterweight_and_rescue_functions_unchanged():
    for prefix,suffix in [('static void GaolService_WeightMoved','static void GaolService_Cabinet'),('static void GaolService_ForceRam','static const struct SceneEntrance')]:
        assert old(SCENE).split(prefix)[1].split(suffix)[0]==current(SCENE).split(prefix)[1].split(suffix)[0]
