"""Ward architecture, gate-state donors and the relocated evidence/release.
Static reachability uses native collision model plus Quest Factory's puzzle solver.
"""
import pytest
from pathlib import Path
import subprocess,sys,re
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim,solve
BASE='7a12c62e2b'; REL='games/tbs/src/map/map_editor_gaolward/'

def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def ward():return core.Map(ROOT,'Field_EditorGaolWard')
def apply(m,name):
    s=(ROOT/'games/tbs/src/scene/gaol_strips.inc').read_text().split('static const struct GaolStrip '+name+'[] = {')[1].split('};')[0]
    for x,y,w,dx,dy in (map(int,r) for r in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',s)):
        if x>=0:m.cells[dy*128+dx:dy*128+dx+w]=m.cells[y*128+x:y*128+x+w]

def test_original_layer_windows_and_templates():
    s=mapfab.Source.get('map_editor_gaolward'); before=mapfab.viewer.grid(old(REL+'map.txt'))[1]
    assert (s.W,s.H,s.offs)==(44,24,[(0,0),(44,0),(0,24)])
    for y in range(24):
        for x in range(26):
            c=before[y*128+x]
            if (x,y) in [(16,7),(23,10)]: assert s.cell(0,x,y)==(c[0],56 if x==16 else 57,c[2])
            else:assert s.cell(0,x,y)==c
            assert s.cell(1,x,y)==before[y*128+28+x]
            assert s.cell(2,x,y)==before[(y+24)*128+x]
    for y in range(128): assert s.d['cells'][y*128+90:(y+1)*128]==before[y*128+90:(y+1)*128]
    assert s.cell(0,39,19)[1]==53 and s.cell(0,37,5)[1]==55
    assert len([(x,y) for y in range(24) for x in range(26,44) if s.cell(0,x,y)[1]==0 and (x,y) not in {(35,21),(36,21),(35,22),(36,22)}])==157

@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_eastern_wing_and_archive_not_bypassed():
    m=ward(); base=list(m.cells);apply(m,'sWardWest'); west,_=sim.reach(m,[(13,22)],dynamic_blocked=[(22,6)])
    assert (5,9) in west and (37,6) not in west and (39,20) not in west and (13,1) not in west
    m.cells[:]=base;apply(m,'sWardEast'); east,_=sim.reach(m,[(13,22)],dynamic_blocked=[(22,6)])
    assert {(37,6),(39,20),(35,12)}<=east and (13,1) not in east
    apply(m,'sWardRelease');apply(m,'sWardBoth'); final,_=sim.reach(m,[(13,22)],dynamic_blocked=[(22,6)])
    assert east|west<=final and (13,1) in final

@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_puzzle_order_with_existing_flags():
    # Model actual gate transitions and earned evidence, not a generic new key quest.
    m=ward();apply(m,'sWardWest'); west,_=sim.reach(m,[(13,22)],dynamic_blocked=[(22,6)])
    apply(m,'sWardEast'); east,_=sim.reach(m,[(13,22)],dynamic_blocked=[(22,6)])
    apply(m,'sWardRelease');apply(m,'sWardBoth'); final,_=sim.reach(m,[(13,22)],dynamic_blocked=[(22,6)])
    def rects(cells):return [[x,y,1,1] for x,y in sorted(cells)]
    plan={'start':['ward',13,22],'goal':['ward',13,1],'puzzles':[
      {'key':'ledger','floor':'ward','at':[5,8]},
      {'key':'selector','floor':'ward','at':[14,16],'requires':['ledger'],'opens':{'ward':rects(east-west)},'closes':{'ward':rects(west-east)}},
      {'key':'marks','floor':'ward','at':[37,5],'requires':['selector']},
      {'key':'release','floor':'ward','at':[39,19],'requires':['ledger','marks'],'opens':{'ward':rects(final-east)}}]}
    result=solve.solve(plan,{'ward':set(west)})
    assert result['solvable'] and result['order']==['ledger','selector','marks','release']

def test_runtime_scope():
    p='games/tbs/src/scene/gaol.c';s=(ROOT/p).read_text();before=old(p)
    assert s.split('static void WardReleaseGuide')[0].endswith(' * is in the service room reached through the eastern ward. */\n')
    assert s[s.index('static void WardRelease(void)'):s.index('/* The former release control')]==before[before.index('static void WardRelease(void)'):before.index('static void WardEnd(void)')]
    assert (ROOT/'games/tbs/src/scene/gaol_strips.inc').read_text()==old('games/tbs/src/scene/gaol_strips.inc')
    assert 'EVENT(WardReleaseGuide)' in s and 'EVENT(WardMarksGuide)' in s
