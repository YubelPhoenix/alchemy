"""Installed authored floors and early-game prerequisites, independent of mock quest generation."""
import json
from collections import deque
from pathlib import Path
import random
import unittest
import mapfab
from dunforge import ArchitecturalFloor

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
NAMES=('access','reflection','spillway','receiver')


def read_floor(name):
    spec=json.loads((HERE/'specs/nythera_facility'/f'{name}.json').read_text())
    w,h=spec['size']
    grid=mapfab.parse_grid((ROOT/'games/tbs/src/map'/f'fab_nythera_{name}'/'map.txt').read_text(),w,h)[0]
    return spec,w,h,{(x,y):grid[y*w+x][1] for y in range(h) for x in range(w)}


def reach(grid,start,extra=(),occupied=()):
    accessible={p for p,b in grid.items() if b in (0,1,2)}|set(extra)
    accessible-=set(occupied)
    assert start in accessible
    seen={start}
    q=deque([start])
    while q:
        x,y=q.popleft()
        for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if p in accessible and p not in seen:
                seen.add(p);q.append(p)
    return seen


def geometry_and_boundary_contract(index,name):
    spec,w,h,grid=read_floor(name)
    plan=json.loads((HERE/'specs/nythera_facility/architecture.json').read_text())['floors']
    floor=ArchitecturalFloor({'architecture':[p['plan'] for p in plan]},index,random.Random(spec['seed']),w,h)
    assert len(floor.rooms)>=3
    edge={(x,y):b for (x,y),b in grid.items() if x in (0,w-1) or y in (0,h-1)}
    assert 0 not in edge.values()
    assert sum(b==1 for b in edge.values())==6
    assert sum(b==2 for b in edge.values())==(0 if name=='receiver' else 6)
    gate={'reflection':{(x,12) for x in range(16,20)},'spillway':{(x,5) for x in range(15,21)}}.get(name,set())
    occupied={'reflection':{(15,20)},'spillway':{(16,22)},'receiver':{(16,11),(16,9)}}.get(name,set())
    start=tuple((spec['entrances'][0]['x'],spec['entrances'][0]['y']))
    target=(spec['entrances'][-1]['x'],spec['entrances'][-1]['y'])
    closed=reach(grid,start,occupied=occupied)
    opened=reach(grid,start,extra=gate,occupied=occupied)
    if gate:
        assert target not in closed
        assert all(grid[p]==255 for p in gate)
        assert target in opened
        assert {(x,y) for (x,y),b in grid.items() if b==0}-occupied<=opened
    else:
        assert {(x,y) for (x,y),b in grid.items() if b==0}-occupied<=opened
    for x,y in occupied:
        assert any(p in closed for p in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)))


def early_puzzle_requires_no_later_character_or_psynergy():
    src=(ROOT/'games/tbs/src/scene/nythera_scene_tables.inc').read_text()
    block=src[src.index('static struct ActorTemplate sNorthroadNytheraReflectionActors'):src.index('/* NorthroadNytheraReceiver')]
    assert 'ABILITY_MOVE' in block and 'ABILITY_FROST' not in block
    assert 'EVENT(Northroad_OperateSpillway)' in block
    callbacks=(ROOT/'games/tbs/src/scene/nythera.c').read_text()
    assert 'gSaveBlock.entrance == 2 && gSaveBlock.sequenceResult == 1' in callbacks


class FacilityContracts(unittest.TestCase):
    @unittest.skip('R664: the four floors were rebuilt from Mercury Lighthouse; tools/qa/test_nythera_lighthouse.py proves their routes, locks and exits')
    def test_all_four_floor_contracts(self):
        for index,name in enumerate(NAMES):
            with self.subTest(floor=name):
                geometry_and_boundary_contract(index,name)

    def test_early_puzzle_contract(self):
        early_puzzle_requires_no_later_character_or_psynergy()


if __name__ == '__main__':
    unittest.main()
