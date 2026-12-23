"""Round187 complete tower regeneration, route and old-save footprint checks."""
from collections import deque
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import observatory_exterior as o

ROOT=o.t.ROOT
MAP=ROOT/'games/tbs/src/map/fab_observatory_exterior'


def behavior(text):
    rows=[line.split() for line in text.splitlines()[1:]]
    return {(x,y):int(rows[y][x].split(':')[1],16) for y in range(o.H) for x in range(o.W)}


def test_exterior_regeneration_and_budgets(tmp_path):
    result=o.build(tmp_path)
    for name in ('map.s','map.txt','metatiles.tsv','shapes.tsv','palette.png','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png'):
        assert __import__('same_file').same(MAP/name,tmp_path/name),name
    assert result['tiles']['unresolved_tile_words']==0
    assert result['tiles']['tiles']<=1024 and result['tiles']['palette_rows']<=14
    assert result['tiles']['rows_beyond_map_palette']==0
    assert result['hall_exit']==o.DOOR


def test_exterior_paths_and_exit_contract():
    cells=behavior((MAP/'map.txt').read_text())
    walk={p for p,v in cells.items() if v!=255}
    seen={o.ENTRY}; q=deque(seen)
    while q:
        x,y=q.popleft()
        for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if p in walk and p not in seen:seen.add(p);q.append(p)
    assert seen==walk and len(seen)>400
    assert cells[o.DOOR]==2 and cells[o.EXIT]==1 and cells[o.ENTRY]==0
    assert cells[o.RETURN]==0  # reciprocal hall return, not on trigger
    assert {p for p,v in cells.items() if v in (1,2)}=={o.DOOR}|{p for p in walk if p[0] in (0,31) or p[1]==35}
    scene=(ROOT/'games/tbs/src/scene/observatory_desert.inc').read_text()
    assert '{1,CONDITION_ALWAYS,328,0,552,FACING_NORTH' in scene
    assert '{2,CONDITION_ALWAYS,296,0,264,FACING_SOUTH' in scene
    assert '{TRIGGER_EXIT,2,CONDITION_ALWAYS,2}' in scene


def test_old_exterior_saves_wake_on_open_ground():
    import re
    cells=behavior((MAP/'map.txt').read_text()); scene=ROOT/'games/tbs/src/scene'
    read=lambda f:[int(v,16) for v in re.findall(r'0x([0-9a-f]{8})ul',(scene/f).read_text())]
    floor,sand=read('observatory_exterior_floor.inc'),read('observatory_footprint_sand.inc'); assert len(floor)==len(sand)==o.H
    assert all(bool(floor[y]>>x&1)==(cells[x,y]==0) for y in range(o.H) for x in range(o.W))
    assert all(not s&~f for s,f in zip(sand,floor)) and sand[o.ENTRY[1]]>>o.ENTRY[0]&1 and not sand[17]>>12&1
    text=(scene/'observatory_desert.inc').read_text()
    assert '!(sObservatoryExteriorFloor[z]&(1ul<<x))' in text and 'Actor_SetPosition(ACTOR_PARTY_LEADER,PIXELS(296),PIXELS(264));' in text and cells[o.RETURN]==0
