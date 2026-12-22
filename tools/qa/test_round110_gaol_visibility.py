"""Round 110: archive-only depth and camera margin, not collision or reward changes."""
import pytest
from round_anchor import anchored
from pathlib import Path
import subprocess,sys,re
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim
BASE='400c9e64fb'
REL='games/tbs/src/map/map_editor_gaolarchive/'
SC='games/tbs/src/scene/'

def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)

@anchored('1f5b15d860')  # round guard: checked at its own round
def test_exact_owned_runtime_scope():
    p=SC+'gaol.c';s=old(p);a=' if(GAOL_IS(GaolArchive)&&GameFlag_Get(FLAG_GAOL_ARCHIVE_OPEN))Apply(sArchiveOpen);'
    b=''' if(GAOL_IS(GaolArchive)) {
  /* Keep the complete actor sprite inside the viewport at the rear register.
   * The archive layout reserves an empty metatile row above each layer. */
  MapGrid_SetCameraBounds(0, -PIXELS(16), PIXELS(416), PIXELS(352));
  if(GameFlag_Get(FLAG_GAOL_ARCHIVE_OPEN))Apply(sArchiveOpen);
 }'''
    assert (ROOT/p).read_text()==s.replace(a,b)
    p=SC+'gaol_strips.inc';assert (ROOT/p).read_text()==old(p).replace('{90, 34, 6, 10, 25}','{90, 34, 6, 10, 26}')
    p=SC+'import/gaol.s';a='\t.include "games/tbs/src/system/overlay.inc"';assert (ROOT/p).read_text()==old(p).replace(a,'\t.set import.MapGrid_SetCameraBounds, 1\n'+a)
    p=REL+'map.s';assert (ROOT/p).read_text()==old(p).replace('map_layer 0, 44,','map_layer 0, 46,')
    assert set(subprocess.check_output(['git','diff','--name-only',BASE,'--','games/'],cwd=ROOT,text=True).splitlines())=={REL+'map.txt',REL+'map.s',SC+'gaol.c',SC+'gaol_strips.inc',SC+'import/gaol.s'}

def test_depth_flags_and_packed_margin():
    src=mapfab.Source.get('map_editor_gaolarchive');before=mapfab.viewer.grid(old(REL+'map.txt'))[1];after=src.d['cells'];expected=list(before)
    def cell(x,y):return before[y*128+x]
    front={(x,y) for cx,cy in [(6,5),(19,11),(14,12),(12,1)] for x in range(cx-1,cx+2) for y in range(cy-1,cy+2) if cell(x,y)[1]==0}
    front|={(x,y) for x in range(10,16) for y in (1,2) if cell(x,y)[1]==0}
    reset={(x+dx,y+dy) for x,y in front for dx in (-1,0,1) for dy in (-1,0,1) if 0<=x+dx<26 and 0<=y+dy<22 and cell(x+dx,y+dy)[1]==0}-front
    reset|={(x,32) for x in range(90,96)}
    assert len(front)==31 and len(reset)==50
    for points,pr in [(front,1),(reset,2)]:
        for x,y in points:
            m,b,z=cell(x,y);assert m<4096 and b==0;expected[y*128+x]=(m|(pr<<14),b,z)
    expected[22*128:22*128+26]=[(0,255,0)]*26
    for y in range(22,44):expected[(y+1)*128:(y+1)*128+26]=before[y*128:y*128+26]
    assert expected==after
    assert src.offs==[(0,0),(26,0),(0,23)]
    for layer,(ox,oy) in enumerate(src.offs):
        assert all(after[((oy-1)%128)*128+ox+x][0]==0 for x in range(26)) and src.transparent(layer,0)
    assert not mapfab.project().render(src.row)[1]

@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_archive_collision_and_open_gate():
    m=core.Map(ROOT,'Field_EditorGaolArchive');closed,_=sim.reach(m,[(12,20)]);assert len(closed)==283
    for sy,dx,dy in [(32,10,3),(33,36,3),(34,10,26)]:
        m.cells[dy*128+dx:dy*128+dx+6]=m.cells[sy*128+90:sy*128+96]
    opened,_=sim.reach(m,[(12,20)]);assert len(opened)==299 and closed<=opened
    assert {(11,1),(13,1),(12,2)}<=opened and (12,1) not in opened
    assert all(m.cell(x,3)['flags']>>2==2 for x in range(10,16))
