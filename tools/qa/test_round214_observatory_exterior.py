"""Round214 roof/apron art may not alter collision, triggers or other maps."""
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[2]
MAP=Path('games/tbs/src/map/fab_observatory_exterior')
BASE='8e89a745b3'
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import observatory_exterior as o
import assetforge

def prior(name):
    return subprocess.check_output(['git','show',f'{BASE}:{MAP/name}'],cwd=ROOT)

def test_exact_collision_and_reciprocal_triggers():
    def cells(raw):
        rows=raw.decode().splitlines()[1:]
        return [[tuple(c.split(':')[1:]) for c in r.split()[:32]] for r in rows[:36]]
    current=cells((ROOT/MAP/'map.txt').read_bytes())
    assert cells(prior('map.txt'))==current
    assert assetforge._connected({(x,y) for y,row in enumerate(current) for x,(beh,_) in enumerate(row) if beh!='ff'})
    for name in ('map.s','shapes.tsv','palette.png','tiles_a.png','tiles_c.png','tiles_d.png'):
        assert prior(name)==(ROOT/MAP/name).read_bytes()

def test_apron_and_crown_regenerate(tmp_path):
    report=o.build(tmp_path)
    assert report['reachable_cells']==314
    assert report['tiles']['tiles']<=1024 and report['tiles']['palette_rows']<=14
    assert report['tiles']['unresolved_tile_words']==0
    assert 'map-local buried sandstone apron' in report['tiles']['sources']
    for name in ('map.txt','metatiles.tsv','tiles_b.png'):
        assert prior(name)!=(ROOT/MAP/name).read_bytes()==(tmp_path/name).read_bytes()
