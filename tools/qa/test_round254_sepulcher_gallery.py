"""Local gallery regression: the existing Force state owns both inner passages."""
import json,sys,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
SPEC='docs/maritime-redevelopment/round240/sepulcher/sepulcher_f2.json'
def test_gallery_scope_and_physics():
    old=m.Builder(json.loads(subprocess.check_output(['git','show','8ff5c640cc:'+SPEC],cwd=ROOT)));old.build()
    new=m.Builder(json.loads((ROOT/SPEC).read_text()));new.build()
    def resolved(b,l,x,y):
        c=b.m.layers[l][y*48+x];i=c[0]&4095
        return (tuple(b.tables.mt[i]) if i<len(b.tables.mt) else i,c[0]&0xf000,c[1],b.tables.shapes[c[2]])
    changed=[(l,x,y) for l in range(3) for y in range(40) for x in range(48) if resolved(old,l,x,y)!=resolved(new,l,x,y)]
    assert changed and all(18<=x<36 and 3<=y<17 for l,x,y in changed)
    assert sum(c[1]==0 for c in new.m.layers[0])-sum(c[1]==0 for c in old.m.layers[0])==49
    src=m.Source.get('fab_sepulcher_f2')
    assert all(src.cell(0,x,y)[1:]==(255,0) for x in (22,23) for y in (9,10))
    assert all(src.cell(0,x,y)[1:]==(0,0) for x in (13,14) for y in (12,13))
    assert all(src.cell(0,x,9)[1:]==(0,0) for x in range(24,36))
    assert all(src.cell(0,x,8)[1]==255 for x in (27,28))
def test_runtime_state_and_solver():
    q=(ROOT/'games/tbs/src/scene/quest_sepulcher.inc').read_text()
    assert q.count('MapGrid_CopyCells(13, 12, 2, 2, 22, 9);')==1
    assert q.count('QuestSepulcher_StateInner();')==2
    c=json.loads((ROOT/'docs/quests/sepulcher.json').read_text());assert c['puzzles']['gallery']['flag']=='weight'
    s=json.loads((ROOT/'docs/maritime-redevelopment/round240/sepulcher/sepulcher_solve.json').read_text());assert [22,9,2,2] in s['blocked']['f2'];assert [22,9,2,2] in s['puzzles'][-1]['opens']['f2']
