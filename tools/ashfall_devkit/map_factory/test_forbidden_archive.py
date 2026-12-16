"""Round149 art-only visible-cell changes and isolated dynamic seal templates."""
import hashlib
from pathlib import Path
import subprocess
import mapfab
import forbidden_archive

ROOT=mapfab.ROOT
MAP=ROOT/'games/tbs/src/map/fab_forbidden_sanctum'
BASE='4b0fe7cc43fd251d20b28b4e2c53377ebfed73ef'

def grid():
    return [r.split() for r in (MAP/'map.txt').read_text().splitlines()[1:]]

def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

from round_anchor import anchored
@anchored("ffaed7ba788c95bcb4ada7f1bd0d7bb049c0fef8")
def test_visible_behavior_and_rite_strips_unchanged():
    rows=grid()
    assert digest(' '.join(':'.join(c.split(':')[1:]) for y in range(42) for c in rows[y][:48]))=='29ac63955876aa42e7306765deaef011bbe5a1d9afdd3292aa631e506ec54323'
    assert digest(' '.join(c for y in range(100,103) for c in rows[y][96:120]))=='561b4a2cd1463ce0ed4bd10a700ee2c92a0622c56ec07c0a3f2081ff53fabdb2'
    s=mapfab.Source.get('fab_forbidden_sanctum')
    assert not s.d['issues']
    assert len(s.d['mt'])>=180 and max(w&1023 for r in s.d['mt'][:180] for w in r)==459
    assert max(w>>12 for r in s.d['mt'][:180] for w in r)==8
    assert s.cell(0,23,5)[1]==51 and s.cell(0,23,34)[1]==50
    assert s.cell(0,38,17)[1]==52
    assert all(s.cell(0,x,y)[1]==255 for x in range(19,29) for y in (1,2))


def test_seal_templates_are_distinct_and_offscreen():
    s=mapfab.Source.get('fab_forbidden_sanctum');cells=s.d['cells']
    for i in range(2):
        closed=cells[100*128+120+i];opened=cells[100*128+122+i]
        assert closed[1:]==(255,0) and opened[1:]==(0,0)
        assert closed[0]!=opened[0] and opened==s.cell(0,23+i,12)
    for ox,oy in s.offs:
        assert all(not (ox<=x<ox+s.W and oy<=100<oy+s.H) for x in range(120,124))
    scene=(ROOT/'games/tbs/src/scene/forbidden_sanctum.inc').read_text()
    assert 'MapGrid_CopyMetatileCellsRect(122, 100, 2, 1, 23, 12)' in scene
    assert 'MapGrid_CopyMetatileCellsRect(120, 100, 2, 1, 23, 12)' in scene


def test_art_regeneration_when_baseline_is_available(tmp_path):
    import pytest
    rel=MAP.relative_to(ROOT)
    p=subprocess.run(['git','cat-file','-e',BASE+'^{commit}'],cwd=ROOT,capture_output=True)
    if p.returncode:pytest.skip('Exact predecessor unavailable in shallow checkout')
    src=tmp_path/'base';src.mkdir()
    for f in MAP.iterdir():
        if f.is_file() and f.suffix in {'.txt','.tsv','.s','.png'}:
            (src/f.name).write_bytes(subprocess.check_output(['git','show',f'{BASE}:{rel/f.name}'],cwd=ROOT))
    out=tmp_path/'out';r=forbidden_archive.polish(src,out)
    assert r=={'tiles':460,'metatiles':180,'palette_rows':9}
    # Round161 added lamps and corrected the misplaced plaque rectangles.
    # Compare exact historical generator output with the actual R149 commit.
    milestone='084ee09dce38aec11c376b7705c2c62bbcfdf515'
    if subprocess.run(['git','cat-file','-e',milestone+'^{commit}'],cwd=ROOT,capture_output=True).returncode:
        pytest.skip('Exact Round149 output unavailable in shallow checkout')
    for f in src.iterdir():assert subprocess.check_output(['git','show',f'{milestone}:{rel/f.name}'],cwd=ROOT)==(out/f.name).read_bytes(),f.name
