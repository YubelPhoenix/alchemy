"""Append-only eastern residence; pin pre-expansion source and protect all four clues."""
from collections import deque
from pathlib import Path
import hashlib,json,sys,subprocess
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab,integrate

def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
def reachable(s,start):
    seen={start};q=deque([start])
    assert s.cell(0,*start)[1]==0
    while q:
        x,y=q.popleft()
        for n in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if n not in seen and 0<=n[0]<s.W and 0<=n[1]<s.H and s.cell(0,*n)[1]==0 and tuple(s.d['shapes'][s.cell(0,*n)[2]])==(0,0,0,0):seen.add(n);q.append(n)
    return seen

def test_old_map_region_exact_except_new_gate_cells():
    s=mapfab.Source.get('map_editor_mournhollow'); assert (s.W,s.H)==(38,24)
    # Preserve the historical expansion snapshot; Round80 edits only art.
    old=mapfab.viewer.grid(subprocess.check_output(['git','show','e383ae4694:games/tbs/src/map/map_editor_mournhollow/map.txt'],cwd=ROOT,text=True))[1]
    def historic(li,x,y):
        ox,oy=s.offs[li];return old[(y+oy)*128+x+ox]
    orig=[historic(li,x,y) for li in range(3) for y in range(24) for x in range(30) if (x,y) not in {(29,8),(29,18)}]
    # The original east-home expansion and Round80 baseline remain independently checked.
    pre_court=mapfab.viewer.grid(subprocess.check_output(['git','show','e7eed6012c:games/tbs/src/map/map_editor_mournhollow/map.txt'],cwd=ROOT,text=True))[1]
    assert all(a[1:]==b[1:] for a,b in zip(pre_court,old))
    assert digest(orig)=='e18679b32f1498f7f4b356fc3726cda5d98019c3d50711a7ff55e02649de437b'
    assert all(s.cell(0,*xy)[1]==0 for xy in [(29,8),(29,18)])

def test_existing_registry_and_new_palette_reuse():
    p=mapfab.project(); rows=integrate.numeric_rows((ROOT/integrate.MAPS_C).read_text()); assert len(rows)>=248
    # Later append-only maps are legitimate. The only approved change to the
    # original prefix is throne palette resource 924 (d7bafb0746).
    prefix=[list(row) for row in rows[:247]]
    assert prefix[186]==[684,686,924,57,58,59]
    prefix[186]=[684,686,56,57,58,59]
    assert digest(prefix)=='7227eca62fe405bdad458bd2f6ba56a4dfe3d6c03eb97ba447d1cfb19cb39f41'
    assert rows[247][1:]==rows[228][1:]
    assert 'MournhollowEastHome' in p.scenes[247]
    assert not p.render(225)[1] and not p.render(247)[1]

def test_both_lanes_all_old_doors_new_door_and_complete_tree_stamps():
    s=mapfab.Source.get('map_editor_mournhollow');seen=reachable(s,(14,21))
    assert len(seen)==456 # Round107: burial court relocation opens one net reachable tile
    assert {(5,8),(15,7),(25,18),(25,7),(12,14),(20,19),(14,22),(15,22),(28,8),(29,8),(34,8),(29,18),(32,18)}<=seen
    assert {(x,y):s.cell(0,x,y)[1] for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1] not in (0,255)}=={(15,6):3,(25,6):5,(5,7):2,(34,7):6,(12,13):50,(25,17):4,(20,20):51,(14,23):1,(15,23):1}
    for x,y in [(30,2),(36,3),(33,17)]:
        for dx in range(2):
            for dy in range(3):
                assert s.cell(0,x+dx,y+dy)[1]==255
                assert all(s.cell(li,x+dx,y+dy)==s.cell(li,dx,2+dy) for li in range(3))

def test_interior_furniture_collision_examine_and_return():
    s=mapfab.Source.get('map_editor_mournholloweasthome');seen=reachable(s,(9,13));assert len(seen)==123
    assert {(9,14),(10,14),(11,8),(10,9),(12,8)}<=seen
    assert {(x,y):s.cell(0,x,y)[1] for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1] not in (0,255)}=={(11,9):50,(9,15):1,(10,15):1}
    c=(ROOT/'games/tbs/src/scene/gaol.c').read_text();assert 'SCENE_EXIT(6,MournhollowEastHome,1)' in c;assert 'SCENE_EXITS(MournhollowEastHome),SCENE_EXIT(1,Mournhollow,6)' in c
    assert '{6,CONDITION_ALWAYS,552,0,136,FACING_SOUTH' in c
    assert '{TRIGGER_EXIT,6,CONDITION_ALWAYS,6}' in next(l for l in c.splitlines() if l.startswith('static const struct Trigger MournhollowTriggers'))
    assert 'GAOL_SCENE(MournhollowEastHome, MournhollowEastHomeEntrances, MournhollowEastHomeExits, noActors, MournhollowEastHomeTriggers)' in c
    assert 'GameFlag_Set' not in c.split('static void MournhollowEastHomeTable(void) {')[1].split('}')[0]
    assert 'PartyInventory' not in c.split('static void MournhollowEastHomeTable(void) {')[1].split('}')[0]
    assert 'EVENT(MournhollowEastHomeTable)' in c
