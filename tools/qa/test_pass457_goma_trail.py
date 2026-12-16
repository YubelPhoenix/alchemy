"""Static source/terrain regression, not a substitute for native traversal."""
import re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/runner'))
import pathing

def test_crate_placement_on_connected_trail():
    src=(ROOT/'games/tbs/src/scene/goma_cave_stream.c').read_text()
    match=re.search(r'SPRITE_CRATE, IF_FLAG_SET\(FLAG_WEYARD_GOMA_DEBRIS_PENDING\), MOVEMENT_TYPE_STAND,\s*PIXELS\((\d+)\), (\d+), PIXELS\((\d+)\)',src)
    assert match
    x,y,z=map(int,match.groups());assert (x,y,z)==(392,0,200)
    assert f'crate->x.fixed == PIXELS({x}) && crate->z.fixed == PIXELS({z})' in src
    m=pathing.load('map_024');_,sim=pathing._modules()
    for px in (x-24,x-16,x,x+16,x+24):
        assert sim.ground_at(m,px,z)==0
        assert pathing.route('map_024',(154,350),(px,z))[1]>0
    assert pathing.route('map_024',(x-24,z),(552,312))[1]>0
