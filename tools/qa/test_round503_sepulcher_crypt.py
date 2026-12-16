"""R503 scoped native donor side crypt; preserve closed gate and old route."""
import json,sys
from round_source_scope import at
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/quest')]
import mapfab as m
import dungeon_architecture as da
import solve
BASE=ROOT/'docs/maritime-redevelopment/round240/sepulcher'
R=ROOT/'docs/round503-evidence'

def geometry():
    old=m.Builder(json.loads((BASE/'sepulcher_f2.json').read_text()));old.build()
    return old

def test_scope_and_loop():
    b=geometry();W,H=b.m.W,b.m.H
    path="games/tbs/src/map/fab_sepulcher_f2/"
    historical=m.parse_grid(at("f1700732ba",path+"map.txt"),W,H)
    mt=m.viewer.table(at("f1700732ba",path+"metatiles.tsv"),["u16"]*4)
    shapes=m.viewer.table(at("f1700732ba",path+"shapes.tsv"),["u8"]*4)
    changes=[]
    for l in range(3):
        for y in range(H):
            for x in range(W):
                a=b.m.layers[l][y*W+x];c=historical[l][y*W+x]
                v=(tuple(b.tables.mt[a[0]&4095]),a[0]&0xf000,a[1],tuple(b.tables.shapes[a[2]]))
                w=(tuple(mt[c[0]&4095]),c[0]&0xf000,c[1],tuple(shapes[c[2]]))
                if v!=w:
                    changes.append((l,x,y));assert 2<=x<=17 and 21<=y<=37
    assert len(changes)==166
    old={(x,y) for y in range(H) for x in range(W) if b.m.layers[0][y*W+x][1]!=255}
    new={(x,y) for y in range(H) for x in range(W) if historical[0][y*W+x][1]!=255}
    assert old<=new and len(new-old)==47 and da.connected(new-old)
    gates={(x,y) for x in (13,14) for y in (15,16)}|{(x,y) for x in (22,23) for y in (9,10)}
    assert not gates&new
    closed=new-{(13,20),(13,9)}
    def graph(mask):return {q:sorted(da.neighbors(q)&mask) for q in mask}
    reach=da.distances(graph(closed),(20,37))
    assert new-old<=reach.keys() and (13,10) not in reach
    original_corridor={(x,y) for x in (14,15) for y in range(27,30)}
    west={q for q in closed if q[0]<=21}-original_corridor
    assert da.distances(graph(west),(20,37))[(13,22)]==26

def test_actual_installed_quest_solver():
    plan=json.loads((R/'solve-plan.json').read_text());base={}
    for f,ref in [('f1','fab_sepulcher_f1'),('f2','fab_sepulcher_f2')]:
        src=m.Source.get(ref);base[f]={(x,y) for y in range(src.H) for x in range(src.W) if src.cell(0,x,y)[1]!=255}
    for solved in ([],['east'],['west'],['east','west'],['east','west','descent']):
        assert tuple(plan['goal']) not in solve.reach(solve.walkable_now(base,plan,solved),plan)
    result=solve.solve(plan,base);assert result['solvable'] and result['order']==['east','west','descent','weight']


def test_runtime_and_dialogue_unchanged():
    import subprocess
    base='0dd14a3e0c3f32e68874eb3bc481eeb0522f3c5d'
    changed=set(subprocess.check_output(['git','diff','--name-only',base,'f1700732ba','--','games/tbs'],cwd=ROOT,text=True).splitlines())
    assert changed=={'games/tbs/src/map/fab_sepulcher_f2/map.txt','games/tbs/src/map/fab_sepulcher_f2/metatiles.tsv'}


def test_processional_court_connects_without_bypassing_rites():
    old=m.Builder(json.loads((BASE/'sepulcher_f1.json').read_text()))
    old.build()
    src=m.Source.get('fab_sepulcher_f1')
    before={(x,y) for y in range(src.H) for x in range(src.W) if old.m.layers[0][y*src.W+x][1]!=255}
    after={(x,y) for y in range(src.H) for x in range(src.W) if src.cell(0,x,y)[1]!=255}
    assert before<=after
    # R539 royal memorials occupy four of the R513-added walkable cells.
    memorials={(19,24),(24,24),(19,25),(24,25)}
    assert not memorials & after
    assert len(after-before)==52 and da.connected(after-before)
    assert not {(x,y) for x in (11,12) for y in (4,5)}&after
    cut={(x,y) for x in (14,15) for y in (17,18)} | {(x,y) for x in (27,28) for y in (21,22)}
    available=after-cut
    graph={cell:sorted(da.neighbors(cell)&available) for cell in available}
    assert (15,27) in da.distances(graph,(28,28))
