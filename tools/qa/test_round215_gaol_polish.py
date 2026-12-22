"""Round215 installed map-local furniture transfer and Eventforge staging."""
import pytest
from pathlib import Path
import sys,json,subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/scene')]
import mapfab,eventforge
BASE='17d864b1a5'
def test_desk_transfer_and_unchanged_gate_donors():
    p='games/tbs/src/map/fab_gaol_service_lower/map.txt'
    old=mapfab.viewer.grid(subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True))[1]
    s=mapfab.Source.get('fab_gaol_service_lower')
    expected={(3,14):5,(4,14):6,(5,14):3,(6,14):4}
    for i,(ox,oy) in enumerate(s.offs):
        for y in range(s.H):
            for x in range(s.W):
                assert s.cell(i,x,y)==old[(oy+y)*128+ox+(expected.get((x,y),x))]
    for x in range(36,42):assert s.d['cells'][32*128+x]==old[32*128+x]
    assert all(s.cell(0,x,y)[1]==0 and s.cell(2,x,y)[0]==0 for x in (6,7) for y in (13,14,15))
def test_eventforge_camera_and_return():
    code=(ROOT/'games/tbs/src/scene/gaol_service_lower.inc').read_text()
    for n in ('request','departure'):
        plan=json.loads((ROOT/f'tools/ashfall_devkit/scene/plans/round204-gaol-{n}.json').read_text())
        assert not eventforge.check(plan)
        assert plan['beats'][0]=={'camera':[104,112]}
        generated=eventforge.to_c(plan).replace("Event_ShowMessageAndWait(GAOL_SURVIVOR_ACTOR, 0);", "Event_ShowMessageAndWait(GAOL_SURVIVOR_ACTOR | SPEAKER_WINDOW_BOTTOM_BAND, 0);")
        if n=='departure':generated=generated.replace('  Event_End();','  GameFlag_Set(FLAG_GAOL_INFIRMARY_ESCORTED);\n  Event_End();')
        assert generated.strip() in code

@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_wrong_force_restores_target():
    code=(ROOT/'games/tbs/src/scene/gaol_service_lower.inc').read_text()
    reject=code.split('if (leader->x.part.pixel<208',1)[1].split('GameFlag_Set(FLAG_GAOL_INFIRMARY_OPEN)',1)[0]
    assert 'Actor_SetPositionAndReset(GAOL_RAM_ACTOR,216,120)' in reject and 'return;' in reject
