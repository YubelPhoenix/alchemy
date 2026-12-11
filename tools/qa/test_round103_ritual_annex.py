"""Round103: preserve the old ritual, gate the new Venus reliquary by earned victory."""
from pathlib import Path
from collections import deque
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
P='games/tbs/src/map/map_192'
def old(name):return subprocess.check_output(['git','show',f'b42c09f062:{P}/{name}'],cwd=ROOT,text=True)
def grid(t):return [[tuple(int(x,16) for x in c.split(':')) for c in r.split()] for r in t.splitlines()[1:]]
def test_old_ritual_exact():
    g=grid(old('map.txt'));s=mapfab.Source.get('map_192')
    assert (s.W,s.H)==(34,16)
    for i,(ox,oy) in enumerate(((0,0),(16,0),(0,13))):
        for y in range(13):
            for x in range(16):
                c=g[y+oy][x+ox]
                if (i,x,y)==(0,14,9):assert c[1]==2;c=(c[0],0,c[2])
                assert s.cell(i,x,y)==c
    assert (ROOT/P/'shapes.tsv').read_text()==old('shapes.tsv')
    a=old('metatiles.tsv').splitlines()[1:];b=(ROOT/P/'metatiles.tsv').read_text().splitlines()[1:]
    assert [r.split() for r in b[:len(a)]]==[r.split() for r in a]
def test_closed_open_and_reciprocal_path():
    s=mapfab.Source.get('map_192'); cells=s.d['cells']
    gate={(15,8),(15,9)}
    assert all(s.cell(0,x,y)[1]==255 for x,y in gate)
    for i in range(3):
        for j in range(2):assert cells[(100+j)*128+96+i]==s.cell(i,13,8+j)
    oldroom={(x,y) for y in range(3,11) for x in range(2,15) if s.cell(0,x,y)[1]!=255}
    newroom={(x,y) for y in range(16) for x in range(16,34) if s.cell(0,x,y)[1] in (0,2,50)}
    assert len(newroom)==62
    def flood(floor):
        found={(8,4)};todo=deque(found)
        while todo:
            x,y=todo.popleft()
            for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if p in floor and p not in found:found.add(p);todo.append(p)
        return found
    assert not flood(oldroom|newroom)&newroom
    assert newroom<=flood(oldroom|newroom|gate)
    assert s.cell(0,26,3)[1]==2 and s.cell(0,26,4)[1]==0 and s.cell(0,26,10)[1]==50
    assert sum(s.cell(0,x,y)[1]==2 for y in range(16) for x in range(34))==1
    text=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text()
    assert '{2, CONDITION_ALWAYS, 424, 0, 72, FACING_SOUTH' in text
    assert 'GameFlag_Get(FLAG_DARK_RIFT_KARIS_BEATEN))\n    UmbralRift_OpenRitualAnnex();' in text
    assert 'EXAMINE_TRIGGER(EXAMINE_SILENT), 50, IF_FLAG_SET(FLAG_DARK_RIFT_KARIS_BEATEN)' in text
    for a,b,c in ((96,15,8),(97,49,8),(98,15,24)):
        assert f'MapGrid_CopyMetatileCellsRect({a}, 100, 1, 2, {b}, {c});' in text

def test_examine_uses_message_encoding_not_item():
    ritual=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text()
    sanctum=(ROOT/'games/tbs/src/scene/forbidden_sanctum.inc').read_text()
    assert 'EVENT(ForbiddenSanctum_ReadInscription)' in ritual
    assert 'EVENT(ForbiddenSanctum_ReadInscription)' in sanctum
    assert 'EVENT(ForbiddenSanctum_ReadRevealHint)' in sanctum
    assert 'MSGNO(MsgWeyardSanctumInscription)' not in ritual+sanctum
    assert "FieldMessage_Show(MsgWeyardSanctumInscription, 1);" in sanctum
    assert "FieldMessage_Show(MsgWeyardSanctumRevealHint, 1);" in sanctum
