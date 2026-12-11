"""Round84 art edits and lookout access, with all previous behavior/shape records preserved."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim
REL='games/tbs/src/map/map_editor_veilrestexterior/'
BASE='40d58ddba2'
def old(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
def test_art_and_physics():
    src=mapfab.Source.get('map_editor_veilrestexterior');before=mapfab.viewer.grid(old(REL+'map.txt'))[1]
    assert len(before)==len(src.d['cells'])==16384
    assert all(a[1:]==b[1:] for a,b in zip(before,src.d['cells']))
    assert sum(a!=b for a,b in zip(before,src.d['cells']))==61
    for f in ('map.s','metatiles.tsv','shapes.tsv','blend.tsv'): assert (ROOT/(REL+f)).read_text()==old(REL+f)
    assert not mapfab.project().render(src.row)[1]
def test_new_lookout_only_blocks_occupied_tile():
    m=core.Map(ROOT,'Field_EditorVeilrestExterior');old_block=[(12,14),(21,11),(22,18)]
    before,_=sim.reach(m,[(16,28)],dynamic_blocked=old_block)
    after,_=sim.reach(m,[(16,28)],dynamic_blocked=old_block+[(13,24)])
    assert before-after=={(13,24)}
    assert {(14,24),(12,24),(13,23),(17,11),(7,13),(6,22),(24,11),(25,22),(17,21),(15,14),(19,16),(12,17)}<=after
