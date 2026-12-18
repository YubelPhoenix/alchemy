"""Sepulcher of Kings local state and geometry guard. No public links or combat allocations."""
from pathlib import Path
import json,sys,subprocess,re
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
BASE='154f4ac34e'
Q=ROOT/'games/tbs/src/scene/quest_sepulcher.inc'
D=ROOT/'docs/maritime-redevelopment/round240/sepulcher'

def test_physical_gates_and_immutable_donors():
    for n,gx,gy,ox,oy in ((1,11,4,11,2),(2,13,15,13,12)):
        src=m.Source.get(f'fab_sepulcher_f{n}')
        for dx in range(2):
            for dy in range(2):
                assert src.cell(0,gx+dx,gy+dy)[1:]==(255,0)
                assert src.cell(0,ox+dx,oy+dy)[1:]==(0,0)
        spec_path = ROOT / ('docs/maritime-redevelopment/round240/sepulcher/sepulcher_f1_current.json' if n == 1 else 'docs/round503-evidence/sepulcher_f2.json')
        spec = json.loads(spec_path.read_text())
        current = m.Builder(spec)
        current.build()
        original = m.Builder(json.loads((D/f'sepulcher_f{n}.json').read_text()))
        original.build()
        old_spec = json.loads((ROOT / 'docs/round513-evidence/sepulcher_f1.json').read_text()) if n == 1 else None
        historical = m.Builder(old_spec) if old_spec is not None else None
        if historical is not None:
            historical.build()
        elevation_spec = json.loads((ROOT / 'docs/round549-evidence/sepulcher-f2.json').read_text()) if n == 2 else None
        elevation = m.Builder(elevation_spec) if elevation_spec is not None else None
        if elevation is not None:
            elevation.build()
        for y in range(current.m.H):
            for x in range(current.m.W):
                locked = any(a<=x<a+w and b<=y<b+h for a,b,w,h in spec['locked'])
                if locked and historical is not None:
                    old_locked = any(a<=x<a+w and b<=y<b+h for a,b,w,h in old_spec['locked'])
                    builder = original if old_locked else historical
                else:
                    builder = original if locked else current
                if elevation is not None and not any(a<=x<a+w and b<=y<b+h for a,b,w,h in elevation_spec['locked']):
                    builder = elevation
                for li in range(3):
                    actual = src.cell(li,x,y)
                    expected = builder.m.layers[li][y*builder.m.W+x]
                    assert (tuple(src.d['mt'][actual[0]&4095]), actual[0]&0xf000, actual[1], tuple(src.d['shapes'][actual[2]])) == (
                        tuple(builder.tables.mt[expected[0]&4095]), expected[0]&0xf000, expected[1], tuple(builder.tables.shapes[expected[2]]))

def test_state_and_progression_guards():
    q=Q.read_text();f=ROOT/'games/tbs/include/flags.h';names=dict(re.findall(r'#define\s+(FLAG_SEPULCHER_\w+)\s+(0x[0-9a-f]+)',f.read_text()))
    assert list(names.values())==[hex(i) for i in range(0xba8,0xbae)]
    assert q.count('GameFlag_Get(FLAG_HOLLOW_CROWN_PROOF)')==2
    assert 'GameFlag_Get(FLAG_SEPULCHER_EAST) && GameFlag_Get(FLAG_SEPULCHER_WEST)' in q
    assert q.count('QuestSepulcher_TryDescent();')==2
    assert 'leader->z.part.pixel <= 328' in q and 'Actor_SetPositionAndReset(9,216,328)' in q
    assert 'PartyInventory_GiveItem(ITEM_PSY_CRYSTAL, 0) != -1' in q
    assert q.count('Actor_SetPosition(9,PIXELS(264),PIXELS(328))')==2

def test_local_runtime_scope():
    changed=set(subprocess.check_output(['git','diff','--name-only',BASE,'ac32a20bd1','--','games/tbs'],cwd=ROOT,text=True).splitlines())
    allowed={'games/tbs/'+p for p in ['include/flags.h','include/scene_ids.h','objects.tsv','src/field/maps.c','src/field/scenes.s','src/scene/import/northroad.s','src/scene/northroad.c','src/scene/northroad_dispatch.inc','src/scene/northroad_scene_tables.inc','src/system/resource/directory.s','text/en.po','src/scene/quest_sepulcher.inc']}
    assert all(p in allowed or p.startswith(('games/tbs/src/map/fab_sepulcher_f1/','games/tbs/src/map/fab_sepulcher_f2/')) for p in changed)
    t=(ROOT/'games/tbs/src/scene/northroad_scene_tables.inc').read_text().split('/* NorthroadSepulcherF1',1)[1]
    assert 'SCENE_EXIT(2, NorthroadSepulcherF2, 1)' in t and 'SCENE_EXIT(1, NorthroadSepulcherF1, 2)' in t
    assert 'WorldMap' not in t and 'PSYNERGY_ON_ACTOR(ABILITY_FORCE), 9, FLAG_SEPULCHER_WEIGHT' in t
