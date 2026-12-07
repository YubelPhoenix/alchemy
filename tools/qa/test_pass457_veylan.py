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
    assert len(old)==247 and len(cur)>=247
    assert cur[244][0]==old[244][0] and cur[245:247]==old[245:]
    d=mapfab.Source.get('fab_port_veylan')
    assert d.row==244 and list(d.labels[1:])==['Field_FabPortVeylan_'+k for k,_ in mapfab.COMPOSITE_SHEETS]
def test_existing_exit_and_actor_contract():
    d=mapfab.Source.get('fab_port_veylan'); assert (d.W,d.H)==(36,30)
    actual={(x,y):d.cell(0,x,y)[1] for y in range(d.H) for x in range(d.W) if 1<=d.cell(0,x,y)[1]<=239}
    assert actual=={(7,11):1,(8,11):1,(18,12):2,(19,12):2,(9,28):3,(10,28):3}
    p='games/tbs/src/scene/northroad_scene_tables.inc'
    current=(ROOT/p).read_text(); old=before(p)
    for key in ('Entrances','Exits','Actors','Triggers'):
        name='sNorthroadPortVeylan'+key+'[] = {'
        assert current.split(name,1)[1].split('};',1)[0]==old.split(name,1)[1].split('};',1)[0]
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
