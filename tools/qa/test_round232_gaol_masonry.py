"""Round232 scope: exact blocked masonry additions, no geometry or event drift."""
from pathlib import Path
import sys,subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
from gaol_masonry_gaps import PATCH
BASE='0c7d4be5d681816cdacd237d9aa2a0765d6347ca'
P='games/tbs/src/map/fab_gaol_service_lower/map.txt'
def test_exact_masonry():
    s=m.Source.get('fab_gaol_service_lower'); old=m.viewer.grid(subprocess.check_output(['git','show',BASE+':'+P],cwd=ROOT,text=True))[1]; expected=list(old)
    assert len(PATCH)==30
    for (x,y),tile in PATCH.items():
        i=(y+32)*128+x
        assert old[i][0]==0 and s.cell(0,x,y)==(0,255,0) and s.cell(1,x,y)[0]==0
        expected[i]=(tile,*old[i][1:])
    assert list(s.d['cells'])==expected
    assert all(a[1:]==b[1:] for a,b in zip(old,s.d['cells']))
def test_runtime_scope():
    assert subprocess.check_output(['git','diff','--name-only',BASE,'--','games'],cwd=ROOT,text=True).splitlines()==[P]
