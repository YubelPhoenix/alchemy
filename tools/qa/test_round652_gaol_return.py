"""R652 native donor passage, gate persistence, scope and physical puzzle contract."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest')]
import mapfab as m
import solve
BASE='23fcc48b4aa71f41bf86ca1b4189857986f006d2'
REF='fab_gaol_detention'
P='games/tbs/src/map/'+REF+'/'
def before(p):
    return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def grids():
    s=m.Source.get(REF)
    return s,m.viewer.grid(before(P+'map.txt'))[1]
def test_scope_and_strips():
    s,old=grids()
    allowed={128*(y+oy)+x+ox for x in range(35,39) for y in range(17,27) for ox,oy in s.offs}|{128*40+x for x in range(62,68)}
    assert {i for i,(a,b) in enumerate(zip(old,s.d['cells'])) if a!=b} <= allowed
    for y in range(17,27):
        for x in (35,38):assert s.cell(0,x,y)[1]==255
        for x in (36,37):assert s.cell(0,x,y)[1]==(255 if y==22 else 0)
    assert s.d['cells'][40*128+62:40*128+68]==old[40*128+50:40*128+56]
    for fname in ('shapes.tsv','metatiles.tsv','map.s'):
        assert (ROOT/P/fname).read_text()==before(P+fname)
def test_quest_solver_actual_grid():
    s,_=grids()
    plan=json.loads((ROOT/'docs/round651-evidence/gaol-quest.json').read_text())
    plan['puzzles'][-1]['opens']['lower'].append([36,22,2,1])
    walk={(x,y) for x in range(s.W) for y in range(s.H) if s.cell(0,x,y)[1]==0}
    # No bypass to treatment before the rescue; records remain independent.
    for keys in (frozenset(),frozenset({'ledger','roster','victory_and_latch'})):
        reachable=solve.reach(solve.walkable_now({'lower':walk},plan,keys),plan)
        assert ('lower',36,16) not in reachable
    result=solve.solve(plan,{'lower':walk})
    assert result['solvable'] and result['order'][-1]=='rescue'
    opened=solve.walkable_now({'lower':walk},plan,frozenset(result['order']))['lower']
    assert all((36,y) in opened for y in range(16,28))
    (ROOT/'docs/round652-evidence/quest-solver.json').write_text(json.dumps(result,indent=2)+'\n')
