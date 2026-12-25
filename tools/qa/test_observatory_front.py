"""The ground before the Observatory (map_factory/observatory_front.py): the way in, the way out, and old saves."""
from collections import deque
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / 'games/tbs/src/map/fab_observatory_exterior'
o = SimpleNamespace(W=32, H=36, DOOR=(18, 15), RETURN=(18, 16), ENTRY=(20, 34), EXIT=(20, 35))


def behavior(text):
    rows=[line.split() for line in text.splitlines()[1:]]
    return {(x,y):int(rows[y][x].split(':')[1],16) for y in range(o.H) for x in range(o.W)}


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
    assert all(not s&~f for s,f in zip(sand,floor)) and sand[o.ENTRY[1]]>>o.ENTRY[0]&1
    text=(scene/'observatory_desert.inc').read_text()
    assert '!(sObservatoryExteriorFloor[z]&(1ul<<x))' in text and 'Actor_SetPosition(ACTOR_PARTY_LEADER,PIXELS(296),PIXELS(264));' in text and cells[o.RETURN]==0
