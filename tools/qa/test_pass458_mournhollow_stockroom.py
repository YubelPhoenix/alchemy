"""Mournhollow expansion preserves old positions, clues, doors and complete art."""
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision')]
import mapfab,core,sim
PARENT='ff329d6471'

def before(name):
    p='games/tbs/src/map/'+name+'/map.txt'
    text=subprocess.check_output(['git','show',PARENT+':'+p],cwd=ROOT,text=True)
    return mapfab.viewer.grid(text)[1]

def test_old_positions_and_clues():
    for name,label,h,w,start,expected,clue in [('map_editor_mournhollowprovisioner','Field_EditorMournhollowProvisioner',17,26,(9,15),171,(12,10)),('map_editor_mournhollowhome','Field_EditorMournhollowHome',16,20,(9,13),120,(8,10))]:
        s=mapfab.Source.get(name);old=before(name)
        assert (s.W,s.H)==(w,h)
        original={(x,y) for y in range(h) for x in range(20) if old[y*128+x][1]==0}
        floor={(x,y) for y in range(h) for x in range(w) if s.cell(0,x,y)[1]==0}
        assert original<=floor and len(floor)==expected
        assert all(s.cell(0,x,y)[2]==old[y*128+x][2] for x,y in original)
        seen,_=sim.reach(core.Map(ROOT,label),[start]);assert floor<=seen
        old_special={(x,y):old[y*128+x] for y in range(h) for x in range(20) if old[y*128+x][1] not in (0,255)}
        assert all(s.cell(0,*xy)==v for xy,v in old_special.items())
        assert s.cell(0,*clue)[1]==50
        assert not mapfab.project().render(s.row)[1]
        windows={(x+ox,y+oy) for ox,oy in s.offs for y in range(h) for x in range(w)}
        assert all(c==(0,255,0) for i,c in enumerate(s.d['cells']) if (i%128,i//128) not in windows)
        expected_special={xy:v[1] for xy,v in old_special.items()}
        if w==26:
            expected_special[(18,9)]=51
            assert (18,9) not in seen and {(18,10),(20,7),(22,7),(22,10)}<=seen
            assert s.d['shapes'][s.cell(0,18,9)[2]]==[0,2,0,0]
        assert {(x,y):s.cell(0,x,y)[1] for y in range(h) for x in range(w) if s.cell(0,x,y)[1] not in (0,255)}==expected_special

def test_inspection_is_not_clue():
    t=(ROOT/'games/tbs/src/scene/gaol.c').read_text()
    body=t.split('static void MournhollowStockPile(void) {',1)[1].split('}',1)[0]
    assert body.strip()=='Event_Start(); FieldMessage_Show(MsgWeyardMournhollowStockPile,1); Event_End();'
    assert 'Read(FLAG_MOURNHOLLOW_PROVISIONER_READ,MsgWeyardMournhollowProvisioner)' in t
    assert 'EXAMINE_TRIGGER(EXAMINE_SILENT),51,CONDITION_ALWAYS,EVENT(MournhollowStockPile)' in t
