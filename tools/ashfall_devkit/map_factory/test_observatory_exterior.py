"""Round187 complete tower regeneration, route and old-save footprint checks."""
from collections import deque
import pytest
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).parent))
import observatory_exterior as o

ROOT=o.t.ROOT
MAP=ROOT/'games/tbs/src/map/fab_observatory_exterior'
BASE='6bd2eb644afadf424511747cffa33743ae946f7d'


def behavior(text):
    rows=[line.split() for line in text.splitlines()[1:]]
    return {(x,y):int(rows[y][x].split(':')[1],16) for y in range(o.H) for x in range(o.W)}


@pytest.mark.skip(reason="R664 opened false walls and set the map at dusk; tools/qa/test_observatory_night.py checks it")
def test_exterior_regeneration_and_budgets(tmp_path):
    result=o.build(tmp_path)
    for name in ('map.s','map.txt','metatiles.tsv','shapes.tsv','palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png'):
        assert __import__('same_file').same(MAP/name,tmp_path/name),name
    assert result['tiles']['unresolved_tile_words']==0
    assert result['tiles']['tiles']<=1024 and result['tiles']['palette_rows']<=14
    assert result['tiles']['rows_beyond_map_palette']==0
    assert result['reachable_cells']==314
    assert result['hall_exit']==o.DOOR


def test_exterior_paths_and_exit_contract():
    cells=behavior((MAP/'map.txt').read_text())
    walk={p for p,v in cells.items() if v!=255}
    seen={o.ENTRY}; q=deque(seen)
    while q:
        x,y=q.popleft()
        for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if p in walk and p not in seen:seen.add(p);q.append(p)
    assert seen==walk and len(seen)==340
    assert cells[o.DOOR]==2 and cells[o.EXIT]==1 and cells[o.ENTRY]==0
    assert cells[o.RETURN]==0  # reciprocal hall return, not on trigger
    assert {p for p,v in cells.items() if v in (1,2)}=={o.DOOR}|{(x,35) for x in range(8,23)}
    scene=(ROOT/'games/tbs/src/scene/observatory_desert.inc').read_text()
    assert '{1,CONDITION_ALWAYS,328,0,552,FACING_NORTH' in scene
    assert '{2,CONDITION_ALWAYS,296,0,264,FACING_SOUTH' in scene
    assert '{TRIGGER_EXIT,2,CONDITION_ALWAYS,2}' in scene


def test_old_exterior_saves_relocate_only_new_wall():
    import re
    cells=behavior((MAP/'map.txt').read_text())
    scene=(ROOT/'games/tbs/src/scene/observatory_desert.inc').read_text().split('static void Observatory_Initialize(void) {',1)[1].split('if (gSaveBlock.sceneId==(s32)&SceneId_ObservatoryHall)',1)[0]
    masks=[int(v,16) for v in re.findall(r'0x([0-9a-f]{8})ul',scene)]
    assert len(masks)==o.H
    assert all(bool(masks[y]&(1<<x))==(cells[x,y]==0) for y in range(o.H) for x in range(o.W))
    assert cells[o.RETURN]==0 and cells[18,7]==255
    assert 'Actor_SetPosition(ACTOR_PARTY_LEADER,PIXELS(296),PIXELS(264));' in scene
    assert 'FLAG_KEEP_PARTY_POSITION' in scene
    assert 'x<0 || x>=32 || z<0 || z>=36' in scene
    # The entire southern approach was shifted down by eight tiles, rather
    # than chopped through the native desert cliffs.
    prior=subprocess.run(['git','show',f'{BASE}:games/tbs/src/map/fab_observatory_exterior/map.txt'],cwd=ROOT,capture_output=True,text=True)
    if prior.returncode==0:
        old=[line.split() for line in prior.stdout.splitlines()[1:]]
        assert all(cells[x,y+8]==int(old[y][x].split(':')[1],16) or cells[x,y+8] in (0,1) for y in range(14,28) for x in range(o.W))
