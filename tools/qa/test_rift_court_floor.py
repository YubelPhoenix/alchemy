"""Static terrain checks and retained native sample bounds, not a new playthrough."""
import gzip
import json
import re
import sys
from round_source_scope import ROOT

sys.path[:0] = [str(ROOT/'tools/qa/collision'), str(ROOT/'tools/ashfall_devkit/map_factory')]
import core
import mapfab
import sim


def test_court_footprints():
    src = (ROOT/'games/tbs/src/scene/umbral_rift.c').read_text()
    assert 'UmbralRift_RestoreCourtFloor();\n    UmbralRift_SettleFracturedPosition();' in src
    grid = mapfab.Source.get('fab_rift_fractured')
    terrain = core.Map(str(ROOT),'Field_FabRiftFractured')
    used = set()
    for name,count in [('Vale',31),('Kalay',12)]:
        body = src.split('s'+name+'CourtFloor[] = {')[1].split('};')[0]
        changed = set()
        for row in re.findall(r'\{(\d+, .*?)\}',body):
            x,y,w,a,b = map(int,row.split(','))
            for i in range(w):
                dx = a+i
                floor = grid.cell(0,x+i,y)
                old = grid.cell(0,dx,b)
                assert old[1:] == floor[1:] == (0,0) and floor[0] != old[0]
                assert all(grid.cell(l,dx,b)==(0,0,0) for l in (1,2))
                assert 15<=dx<=36 and 32<=b<=38 and (dx,b) not in used
                used.add((dx,b))
                changed.add((dx,b))
                terrain.cells[b*128+dx] = floor
        assert len(changed)==count, len(changed)
    assert grid.cell(0,33,35)[1]==41
    assert sim.walk(terrain,248,600,0,320)['final']==(568,600)
    assert sim.walk(terrain,568,600,8,320)['final']==(248,600)
    assert sim.walk(terrain,568,520,4,80)['final']==(568,600)


def test_diagonal_wall_bounds():
    m = core.Map(str(ROOT),'Field_FabRiftFractured')
    sealed = {(x,z) for x in (36,37) for z in range(7,18)}
    assert all(m.cell(x,z)['behavior']==255 for x,z in sealed)
    for filename,label in [('final-diagonal','diagonal-wall'),('final-southeast','diagonal-edge')]:
        path = ROOT/'docs/round654-evidence'/(filename+'-traverse_report.json.gz')
        with gzip.open(path) as stream:
            samples = json.load(stream)['probes'][label]['samples']
        assert len(samples)>=4
        assert all(s['scene']==267 and (int(s['x']//16),int(s['z']//16)) not in sealed for s in samples)
    starts = {(x,z) for x in (34,35) for z in range(7,18)}
    starts.update((x,18) for x in (35,36,37))
    for x,z in sorted(starts):
        if m.cell(x,z)['behavior']!=0:
            continue
        for heading in (2,14,10,6):
            for offset in (-4,0,4):
                px,pz=x*16+8+offset,z*16+8
                for length in range(2,34,2):
                    end=sim.walk(m,px,pz,heading,length)['final']
                    assert (end[0]//16,end[1]//16) not in sealed
