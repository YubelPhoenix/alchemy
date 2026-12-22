"""Pin generated summit assets and TBS route; native evidence is separate."""
import pytest
from pathlib import Path
from collections import deque
import sys
sys.path.insert(0,str(Path(__file__).parent))
import observatory_summit as s
from observatory_ankohl import t

@pytest.mark.skip(reason="R664 finishes these maps with observatory_night.py; tools/qa/test_observatory_night.py checks the installed files.")
def test_summit_export_and_connected_climbs(tmp_path):
    report=s.build(tmp_path)
    installed=t.ROOT/'games/tbs/src/map/fab_observatory_desert_summit'
    for name in ('map.s','map.txt','metatiles.tsv','shapes.tsv','palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png'):
        if name in ('map.txt','metatiles.tsv'):                # atmosphere/summit_heat.py adds its frames after the generated rows
            assert (installed/name).read_text().split()[:len((tmp_path/name).read_text().split())]==(tmp_path/name).read_text().split(),name
        elif name=='tiles_b.png':
            from PIL import Image
            assert all(p==q for p,q in zip(Image.open(tmp_path/name).tobytes(),Image.open(installed/name).tobytes()) if p),name
        else: assert __import__('same_file').same(installed/name,tmp_path/name),name
    grid=[l.split() for l in (tmp_path/'map.txt').read_text().splitlines()[1:]]
    def cell(x,y):return tuple(int(v,16) for v in grid[y][x].split(':'))
    assert cell(*s.EXIT)[1:]==(1,2)
    assert cell(*s.CHEST)[1:]==(101,0)
    assert cell(*s.RECORD)[1:]==(51,0)
    assert cell(*s.BATTLE_RETURN)[1:]==(0,0)
    walk={(x,y) for y in range(s.H) for x in range(s.W) if cell(x,y)[1]!=255}
    climbs={frozenset(c) for c in s.CLIMBS}
    for top,bottom in s.CLIMBS:
        assert cell(*top)[1]==cell(*bottom)[1]==253
        assert cell(*top)[2]==cell(*bottom)[2]+1
    seen={s.ENTRY}; q=deque(seen)
    while q:
        p=q.popleft();x,y=p
        for nxt in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
            if nxt not in walk or nxt in seen:continue
            if cell(*p)[2]!=cell(*nxt)[2] and frozenset((p,nxt)) not in climbs:continue
            seen.add(nxt);q.append(nxt)
    assert seen==walk and len(seen)==report['walkable']
    # The entire scenic plane is filled, not just the pixels in the preview.
    assert all(cell(x,y+s.H)[0]&4095 for y in range(s.H) for x in range(s.W))
    asm=(tmp_path/'map.s').read_text()
    assert 'map_header 0, 0, 64, 48, 2, 2, 3' in asm
    assert 'map_layer 0, 48, 12, 12' in asm
    assert 'treasure_spot 18, 14, 101' in asm
    assert report['tiles']['tiles']<=1024 and report['tiles']['palette_rows']<=14
