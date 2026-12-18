"""Detention-floor native art priority correction; no physical or packed-state drift."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m,integrate
from gaol_detention_priority import CELLS,paint
BASE='ff5734ee70b887d94ea2baa8431d3eb18be724e2'
P='games/tbs/src/map/fab_gaol_detention/'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def test_only_art_changes_and_packed_strips_preserved():
 s=m.Source.get('fab_gaol_detention');before=m.viewer.grid(old(P+'map.txt'))[1];after=s.d['cells'];ox,oy=s.offs[2]
 assert {i for i,(a,b) in enumerate(zip(before,after)) if a!=b}=={128*y+x for x,y in CELLS}|{128*(y+oy)+x+ox for x,y in CELLS}
 assert all(a[1:]==b[1:] for a,b in zip(before,after))
 assert (ROOT/P/'shapes.tsv').read_text()==old(P+'shapes.tsv')
 assert s.d['header'][4:7]==[3,1,1]
 for (x,y),fg in CELLS.items():
  base=before[y*128+x][0]; original=paint(s.d,0,s.d['mt'][base&4095]);original.alpha_composite(paint(s.d,2,s.d['mt'][fg]));actual=paint(s.d,0,s.d['mt'][s.cell(0,x,y)[0]&4095]);assert original.tobytes()==actual.tobytes(),(x,y)
  assert s.cell(2,x,y)==(0,0,0)
def test_append_only_resources():
 oldrows=integrate.numeric_rows(old(integrate.MAPS_C));newrows=integrate.numeric_rows((ROOT/integrate.MAPS_C).read_text());s=m.Source.get('fab_gaol_detention')
 assert len(newrows)==len(oldrows) and [i for i,(a,b) in enumerate(zip(oldrows,newrows)) if a!=b]==[s.row]
 assert newrows[s.row][0]==oldrows[s.row][0] and newrows[s.row][3:]==oldrows[s.row][3:]
 oldentries=m.viewer.directory(old(integrate.DIRECTORY));newentries=m.viewer.directory((ROOT/integrate.DIRECTORY).read_text());assert newentries[:-2]==oldentries
 assert newentries[-2:]==['Tileset_FabGaolDetentionPalette','Tileset_FabGaolDetentionTilesA']
 assert (ROOT/'games/tbs/src/scene/gaol_detention.inc').read_text()==old('games/tbs/src/scene/gaol_detention.inc')
