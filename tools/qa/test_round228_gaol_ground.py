"""Exact native-pixel floor restoration, no collision, priority or resource index drift."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m,integrate
from gaol_ground_details import CELLS,paint
from gaol_masonry_gaps import PATCH as MASONRY_232
BASE='f22f267f39'
P='games/tbs/src/map/fab_gaol_service_lower/'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def test_only_ground_art_cells_changed():
 s=m.Source.get('fab_gaol_service_lower');before=m.viewer.grid(old(P+'map.txt'))[1];after=s.d['cells']
 changed={i for i,(a,b) in enumerate(zip(before,after)) if a!=b}
 assert changed=={128*y+x for x,y in CELLS}|{128*(y+32)+x for x,y in {(4,20),(2,21),(3,21),(4,21),(5,21),(9,22),(8,23),(8,24),(9,24),(8,29),(9,29)}}|{128*(y+32)+x for x,y in MASONRY_232}
 assert all(a[1:]==b[1:] for a,b in zip(before,after))
 assert s.d['header'][4:7]==[3,1,1]
 for (x,y),fg in CELLS.items():
  base=before[y*128+x][0]; original=paint(s.d,0,s.d['mt'][base&4095]);original.alpha_composite(paint(s.d,2,s.d['mt'][fg]));actual=paint(s.d,0,s.d['mt'][s.cell(0,x,y)[0]&4095]);assert original.tobytes()==actual.tobytes()
  assert s.cell(2,x,y)[0]==0

def test_append_only_resources():
 oldrows=integrate.numeric_rows(old(integrate.MAPS_C));newrows=integrate.numeric_rows((ROOT/integrate.MAPS_C).read_text());s=m.Source.get('fab_gaol_service_lower')
 assert len(newrows)==len(oldrows) and [i for i,(a,b) in enumerate(zip(oldrows,newrows)) if a!=b]==[s.row]
 assert newrows[s.row][0]==oldrows[s.row][0] and newrows[s.row][3:]==oldrows[s.row][3:]
 oldentries=m.viewer.directory(old(integrate.DIRECTORY));newentries=m.viewer.directory((ROOT/integrate.DIRECTORY).read_text());assert newentries[:-2]==oldentries
 assert newentries[-2:]==['Tileset_FabGaolServiceLowerPalette','Tileset_FabGaolServiceLowerTilesA']
