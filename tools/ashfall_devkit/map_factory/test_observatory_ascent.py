"""Pin the native-format ascent export and its actual climb/exit contract."""
import pytest
from pathlib import Path
import sys, hashlib
sys.path.insert(0,str(Path(__file__).parent))
import observatory_ascent as a


@pytest.mark.skip(reason="R664 finishes these maps with observatory_night.py; tools/qa/test_observatory_night.py checks the installed files.")
def test_ascent_regeneration(tmp_path):
    report=a.build(tmp_path)
    installed=a.t.ROOT/'games/tbs/src/map/fab_observatory_ascent'
    for name in ('map.s','map.txt','metatiles.tsv','shapes.tsv','palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png'):
        historical = {'map.s': 'b2ee59c42fffd5eb1aa8b43d9db274b712a0d3f83f97ffca9528d81fb3aaa317', 'map.txt': '861ede35ca5552e80b558a41276ce1ca55aafeca06a27bb61d8b2e89f3723bcb', 'tiles_a.png': '628f6a9960f1599e34e488f35a02843691345e1f15225b22d25ca09baf0abb3b', 'metatiles.tsv': '3ee3358a2e0995874343428773ab1ba243a9365facb79a03a1ba4c167da6b7ef'}
        if name in historical:
            data=__import__('PIL.Image').Image.open(tmp_path/name).tobytes() if name.endswith('.png') else (tmp_path/name).read_bytes()      # pixels: PNG packing varies
            assert hashlib.sha256(data).hexdigest()==historical[name],name
        else:
            assert __import__('same_file').same(installed/name,tmp_path/name),name
    assert report['height_pixels']==32
    assert report['tiles']['unresolved_tile_words']==0
    assert report['tiles']['tiles']<=1024 and report['tiles']['palette_rows']<=14
    # Layer 0 has actual TBS climb behaviors, two distinct heights,
    # reciprocal trigger cells, and a closed wall everywhere else on the lip.
    grid=[line.split() for line in (tmp_path/'map.txt').read_text().splitlines()[1:]]
    def attr(x,y):
        return tuple(int(v,16) for v in grid[y][x].split(':')[1:])
    assert attr(*a.TOP)==(253,1)
    assert attr(*a.BOTTOM)==(253,0)
    assert attr(*a.EXIT_LOWER)==(1,0)
    assert attr(*a.EXIT_UPPER)==(2,1)
    assert all(attr(x,10)==(255,1) for x in range(5,16) if x!=a.X)


def test_ladder_art_matches_projected_landings_and_actor_priority(tmp_path):
    report=a.build(tmp_path)
    assert report['ladder_art_projected_span']==[136,184]
    assert report['ladder_art_layer']==2
    lines=[line.split() for line in (tmp_path/'map.txt').read_text().splitlines()[1:]]
    # Middle plane origin is (0,20) in metatile units; foreground (20,0).
    # The art spans half of row 8, rows 9/10, half of row 11.
    for y in range(8,12):
        assert int(lines[y][20+a.X].split(':')[0],16)==0
        assert int(lines[y+20][a.X].split(':')[0],16)&4095
    assert 'map_header 0, 0, 40, 40, 3, 1, 2, 1, 1, 1, 0, 0' in (tmp_path/'map.s').read_text()
