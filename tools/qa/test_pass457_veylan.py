"""Port Veylan's existing IDs, exits and native animated graphics are preserved."""
import json, sys, subprocess
from collections import deque
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
import integrate
BASE='2108e804a7'
def before(path):
    return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT,text=True)
def test_map_registry_append_only():
    p=integrate.MAPS_C
    old=integrate.numeric_rows(before(p)); cur=integrate.numeric_rows((ROOT/p).read_text())
    # Other Pass457 visual drafts may already change other rows. Preserve this
    # map's ID and both original interior rows, rather than asserting against
    # unrelated artwork updates.
    # Three later registered maps follow the original Veylan additions:
    # Convergence Nexus, Fractured Worlds, and Forsaken Archive. Keep the
    # exact appended rows checked, rather than accepting arbitrary growth.
    assert len(old)==247 and len(cur)==254
    assert cur[251:254]==[
        [925,698,910,911,912,913],
        [926,927,928,929,930,931],
        [932,933,934,935,936,937],
    ]
    assert cur[247]==[920,876,816,817,818,819]
    assert [row[0] for row in cur[248:251]]==[921,922,923]
    assert cur[244][0]==old[244][0] and cur[245:247]==old[245:]
    d=mapfab.Source.get('fab_port_veylan')
    assert d.row==244 and list(d.labels[1:])==['Field_FabPortVeylan_'+k for k,_ in mapfab.COMPOSITE_SHEETS]
def test_existing_exit_and_actor_contract():
    d=mapfab.Source.get('fab_port_veylan'); assert (d.W,d.H)==(36,30)
    actual={(x,y):d.cell(0,x,y)[1] for y in range(d.H) for x in range(d.W) if 1<=d.cell(0,x,y)[1]<=239}
    assert actual=={(7,11):1,(8,11):1,(18,12):2,(19,12):2,(9,28):3,(10,28):3,(3,11):4,(22,9):5,(4,27):6}
    p='games/tbs/src/scene/northroad_scene_tables.inc'
    current=(ROOT/p).read_text(); old=before(p)
    for key in ('Entrances','Exits','Actors','Triggers'):
        name='sNorthroadPortVeylan'+key+'[] = {'
        actual=current.split(name,1)[1].split('};',1)[0]
        expected=old.split(name,1)[1].split('};',1)[0]
        # Experimental build may append exactly one guarded berth attendant
        # and its talk trigger. Every original row, including their order,
        # must still match. No blanket ignoring conditional rows.
        if key == 'Entrances':
            extra = ''.join(f'{{ {e}, CONDITION_ALWAYS, {x}, 0, {z}, FACING_SOUTH, 0, -1, -1, -1, -1, 0 }},\n' for e,x,z in [(4,56,200),(5,360,168),(6,72,456)])
            expected=expected.replace('{ SCENE_TABLE_END },',extra+'{ SCENE_TABLE_END },')
        elif key == 'Exits':
            extra = ''.join(f'SCENE_EXIT({e}, NorthroadVeylan{name}, 1),\n' for e,name in [(4,'Netmaker'),(5,'QuayHome'),(6,'PilotHome')])
            expected=expected.replace('SCENE_EXITS_END,',extra+'SCENE_EXITS_END,')
        elif key == 'Actors':
            add=('#if ASHFALL_NAVAL_EASTERN\n'
                 '    { SPRITE_MAN_IN_BLUE_BANDANA, CONDITION_ALWAYS, MOVEMENT_TYPE_STAND, PIXELS(536), PIXELS(0), PIXELS(104), FACING_SOUTH, TALK_FACING_PARTY, 0 },\n'
                 '#endif\n')
            assert actual.count(add)==1
            expected=expected.replace('    { SCENE_TABLE_END',add+'    { SCENE_TABLE_END')
        elif key == 'Triggers':
            add='    { TRIGGER_TALK, 11, CONDITION_ALWAYS, EVENT(Northroad_TalkVeylanBerth) },\n'
            assert actual.count(add)==1
            expected=expected.replace('    { TRIGGER_STEP, 3, CONDITION_ALWAYS, EVENT(Northroad_LeavePortVeylan) },',add+'    { TRIGGER_STEP, 3, CONDITION_ALWAYS, EVENT(Northroad_LeavePortVeylan) },')
            extra=''.join(f'    {{ TRIGGER_EXIT, {e}, CONDITION_ALWAYS, {e} }},\n' for e in (4,5,6))
            expected=expected.replace('    { TRIGGERS_END },',extra+'    { TRIGGERS_END },')
        assert actual==expected
    for xy in [(9,26),(8,12),(19,13),(12,16),(22,22),(17,19)]:
        assert d.cell(0,*xy)[1]==0
        assert tuple(d.d['shapes'][d.cell(0,*xy)[2]])==(0,0,0,0)
def test_berth_reachable_and_water_blocked():
    d=mapfab.Source.get('fab_port_veylan')
    def floor(x,y):
        _,b,z=d.cell(0,x,y)
        return b==0 and tuple(d.d['shapes'][z])==(0,0,0,0)
    q=deque([(9,26)]); seen={(9,26)}
    while q:
        x,y=q.popleft()
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            a,b=x+dx,y+dy
            if 0<=a<36 and 0<=b<30 and (a,b) not in seen and floor(a,b):
                seen.add((a,b));q.append((a,b))
    assert {(8,12),(19,13),(28,22),(31,13),(32,13),(33,8),(33,6)}<=seen
    for x,y in [(34,8),(34,13),(32,14),(33,14),(30,10),(31,10),(32,5),(33,5)]:
        assert d.cell(0,x,y)[1]==255

def test_composite_is_reproducible_with_animation():
    spec=json.loads((ROOT/'tools/ashfall_devkit/map_factory/specs/port_veylan.json').read_text())
    b=mapfab.Builder(spec);b.build(); d=mapfab.Source.get('fab_port_veylan')
    assert b.comp.unresolved==0 and len(b.comp.tiles)<=1024 and len(b.comp.rows)<=14
    assert all(b.m.layers[li][y*36+x]==d.cell(li,x,y) for li in range(3) for y in range(30) for x in range(36))
    script=b.comp.anim_script(); assert script and len(b.comp.d_tiles)<=512
    assert script==(ROOT/'games/tbs/src/map/fab_port_veylan/tileset_anims.tsv').read_text()
    inv=d.d['animationInventory']; assert inv['frameCommands']>0 and inv['destinationTiles']


def test_residential_rooms_and_clean_donor_crops():
    spec=json.loads((ROOT/'tools/ashfall_devkit/map_factory/specs/port_veylan.json').read_text())
    b=mapfab.Builder(spec);b.build()
    assert b.lib.prefabs['warehouse']['tags'].count('exclude=0:0:3:1')==1
    assert 'exclude=0:1:2:1' in b.lib.prefabs['warehouse']['tags']
    assert 'exclude=0:0:1:5' in b.lib.prefabs['coast_north']['tags']
    assert not any(p['prefab']=='tree_grove' for p in b.m.placements)
    text=(ROOT/'games/tbs/src/scene/northroad_scene_tables.inc').read_text()
    for i,name in enumerate(('Netmaker','QuayHome','PilotHome'),4):
        assert f'SCENE_EXIT({i}, NorthroadVeylan{name}, 1)' in text
        assert f'SCENE_EXIT(1, NorthroadPortVeylan, {i})' in text
        assert f'MSGNO(MsgVeylanResidential{name}Thought)' in text


def test_raised_garden_has_real_height_stairs_and_boundaries():
    d=mapfab.Source.get('fab_port_veylan')
    def cell(x,y):
        _,beh,z=d.cell(0,x,y);return beh,tuple(d.d['shapes'][z])
    assert cell(15,25)==(0,(0,4,0,0))
    assert cell(15,28)==(0,(0,0,0,0))
    assert cell(15,26)==(0,(2,4,2,0))
    assert cell(15,27)==(0,(2,2,0,0))
    for y in range(23,28):
        assert cell(12,y)[0]==255 and cell(18,y)[0]==255
    for x in range(12,19):
        assert cell(x,23)[0]==255
    for x in (12,13,14,17,18):
        assert cell(x,27)[0]==255
    spec=json.loads((ROOT/'tools/ashfall_devkit/map_factory/specs/port_veylan.json').read_text())
    b=mapfab.Builder(spec);b.build();r=mapfab.reachability(b)
    assert r['status']=='passed' and not r['unreachable_targets']
