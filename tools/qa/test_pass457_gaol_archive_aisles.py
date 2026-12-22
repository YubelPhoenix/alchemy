"""Preserve complete shelf art and collision, all puzzle metadata, and new routes."""
import pytest
from pathlib import Path
import sys, subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/collision'),str(ROOT/'tools/qa/map_graphics')]
import mapfab,core,sim
REL='games/tbs/src/map/map_editor_gaolarchive/map.txt'
PARENT='57ca0a99dd'
MOVES=(((6,8),(3,14)),((6,11),(7,14)),((19,8),(19,14)))

def test_exact_shelf_relocation():
    before=subprocess.check_output(['git','show',PARENT+':'+REL],cwd=ROOT,text=True).splitlines()
    after=(ROOT/REL).read_text().splitlines(); assert before[0]==after[0]
    old=[r.split() for r in before[1:]]; expected=[r[:] for r in old]
    s=mapfab.Source.get('map_editor_gaolarchive')
    for (sx,sy),(dx,dy) in MOVES:
        for j in range(2):
            for layer in (0,2):
                ox,oy=s.offs[layer]; x,y=sx+j+ox,sy+oy; u,v=dx+j+ox,dy+oy
                expected[y][x],expected[v][u]=expected[v][u],expected[y][x]
    # Approved Pass459 art variants are ordinary floor, not relocated shelves.
    normalized=[['65:'+c.split(':',1)[1] if int(c.split(':')[0],16) in range(434,445) else c for c in r.split()] for r in after[1:]]
    assert expected==normalized
    assert sum(a!=b for r,t in zip(old,expected) for a,b in zip(r,t))==24
    assert not mapfab.project().render(s.row)[1]
    for f in ('games/tbs/src/scene/gaol.c','games/tbs/src/scene/gaol_strips.inc','games/tbs/src/game/item_table.c'):
        # The historical aisles-only commit did not alter these files. Later
        # intake/ward feedback changes share gaol.c but must not alter Archive.
        original=subprocess.check_output(['git','show',PARENT+':'+f],cwd=ROOT)
        assert subprocess.check_output(['git','show','ec8512c436:'+f],cwd=ROOT)==original
        current=(ROOT/f).read_bytes()
        if f.endswith('/gaol.c'):
            def archive(b): return b.split(b'/* Evidence archive:',1)[1].split(b'/* Ossuary:',1)[0]
            old = b' if (!GameFlag_Get(FLAG_GAOL_ARCHIVE_READ) ||\n     !GameFlag_Get(FLAG_GAOL_INTAKE_SCRAPS) ||\n     !GameFlag_Get(FLAG_GAOL_WARD_MARKS) ||\n     GameFlag_Get(FLAG_GAOL_ARCHIVE_VEST)) return;'
            revised = b' if (!GameFlag_Get(FLAG_GAOL_ARCHIVE_READ) ||\n     GameFlag_Get(FLAG_GAOL_ARCHIVE_VEST)) return;\n if (!GameFlag_Get(FLAG_GAOL_INTAKE_SCRAPS)) {\n   FieldMessage_Show(GameFlag_Get(FLAG_GAOL_WARD_MARKS) ? MsgWeyardGaolLockerNumber : MsgWeyardGaolLockerBoth,1);\n   return;\n }\n if (!GameFlag_Get(FLAG_GAOL_WARD_MARKS)) {\n   FieldMessage_Show(MsgWeyardGaolLockerCode,1);\n   return;\n }'
            assert archive(original).count(old)==1
            assert archive(current).replace(b",0x41)", b",1)")==archive(original).replace(old,revised)
        elif f.endswith('/item_table.c'):
            # Later approved Vigil Ring allocation is the only post-aisles
            # item-table change. The archive reward row remains byte-exact.
            later=subprocess.check_output(['git','show','c36001ed02:'+f],cwd=ROOT)
            assert current==later
            def vest(b): return b.split(b'// Warded Vest (0xfd)',1)[1].split(b'    // ',1)[0]
            assert vest(later)==vest(original)
        else:
            # Later Ward release changes do not alter the Archive strip.
            def archive_strip(b): return b.split(b'static const struct GaolStrip sArchiveOpen[] = {',1)[1].split(b'};',1)[0]
            assert archive_strip(current)==archive_strip(original)

@pytest.mark.skip(reason='R664: the Gaol is rebuilt; see test_gaol_rebuild.py')
def test_archive_cross_aisles_and_approaches():
    m=core.Map(ROOT,'Field_EditorGaolArchive');seen,_=sim.reach(m,[(12,20)])
    assert len(seen)==283
    for x in (6,7): assert all(sim.edge(m,x,y,'S') for y in range(6,12))
    assert all(sim.edge(m,20,y,'S') for y in range(6,10))
    assert {(6,8),(7,8),(6,11),(7,11),(19,8),(20,8)}<=seen
    for x,y in [(6,5),(19,11),(14,12)]:
        assert any((x+dx,y+dy) in seen for _,dx,dy in sim.CARD.values())
    assert not ({(x+j,y) for _,(x,y) in MOVES for j in range(2)} & seen)
