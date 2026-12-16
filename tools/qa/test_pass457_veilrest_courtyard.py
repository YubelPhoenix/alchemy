"""Preserve all original map metadata and exact garden/courtyard art edits."""
from pathlib import Path
import sys, subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision'),str(ROOT/'tools/qa/map_graphics')]
import mapfab,core,sim
REL='games/tbs/src/map/map_editor_veilrestexterior/map.txt'
PARENT='586f07c357'

def test_exact_art_transaction():
    before=subprocess.check_output(['git','show',PARENT+':'+REL],cwd=ROOT,text=True).splitlines()
    after=subprocess.check_output(['git','show','40d58ddba2:'+REL],cwd=ROOT,text=True).splitlines()
    assert before[0]==after[0] and len(before)==len(after)
    expected={0:{(12,15),(12,16),(12,17),(17,17),(13,18),(14,18),(15,18),(16,18),(13,19),(14,19),(12,20),(13,20),(14,20),(12,21),(13,21),(14,21),(13,22),(14,22),(15,22),(16,22)},1:{(12,15),(15,17),(13,20),(14,21)},2:{(12,15),(12,16),(15,17),(16,17),(13,20),(14,21)}}
    source=mapfab.Source.get('map_editor_veilrestexterior')
    wanted={(x+source.offs[l][0],y+source.offs[l][1]):[0x80d4,0x1a,0x801a][l] for l,cs in expected.items() for x,y in cs}
    actual={}
    for y,(a,b) in enumerate(zip(before[1:],after[1:])):
        assert len(a.split())==len(b.split())==128
        for x,(old,new) in enumerate(zip(a.split(),b.split())):
            assert old.split(':')[1:]==new.split(':')[1:]
            if old!=new:actual[x,y]=int(new.split(':')[0],16)
    assert actual==wanted and len(actual)==30
    assert not mapfab.project().render(source.row)[1]

def test_native_terrain_model_keeps_garden_and_house_approaches():
    m=core.Map(ROOT,'Field_EditorVeilrestExterior')
    seen,_=sim.reach(m,[(16,28)],strict=True,dynamic_blocked=[(12,13),(23,12),(22,18),(13,24)])
    assert {(17,12),(7,14),(6,22),(24,12),(25,22),(17,21),(15,14),(19,16),(12,17)}<=seen
