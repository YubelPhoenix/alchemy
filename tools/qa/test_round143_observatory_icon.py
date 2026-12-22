"""Round143 source checks; not native playthrough acceptance."""
from collections import deque
from pathlib import Path
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SPR = ROOT / 'games/tbs/src/graphics/sprite'
RUNNER = ROOT / 'tools/ashfall_devkit/runner'
sys.path.insert(0, str(RUNNER))
from naval_extended_world import ExtendedTerrain
from naval_terrain import land


def test_original_icon_registered_in_every_bank():
    with Image.open(SPR / 'spr_098.png') as im, Image.open(SPR / 'spr_267.png') as donor:
        assert im.mode == 'P' and im.size == (32, 32)
        assert im.getpalette()[:672] == donor.getpalette()[:672]
        assert im.info['transparency'] == 0
        assert 0 in im.tobytes() and max(im.tobytes()) <= 223
        assert im.tobytes() != donor.tobytes()
    entry = 'SPR_098\t32\t32\t0x180\t11\t0\t12\t24\t16\t0\tSPR_098\tSPR_098'
    for bank in ('sprites', 'spriteja', 'spriteit'):
        assert (SPR / f'{bank}.tsv').read_text().splitlines().count(entry) == 1
    assert (SPR / 'layout.tsv').read_text().splitlines().count('SPR_098') == 1
    assert (SPR / 'spr_098.tsv').read_bytes() == (SPR / 'spr_267.tsv').read_bytes()
    assert 'SPRITE_WORLD_MAP_OBSERVATORY = 0x62' in (ROOT / 'games/tbs/include/sprite_ids.h').read_text()


def test_open_icon_and_reciprocal_exit():
    s = (ROOT / 'games/tbs/src/scene/world_map.c').read_text()
    assert 'SPRITE_WORLD_MAP_OBSERVATORY, CONDITION_ALWAYS,' in s                          # the author, 2026-12-22: not locked to Heart
    assert 'HEART' not in s.split('static void WorldMap_EnterObservatory(void) {',1)[1].split('}',1)[0]
    assert 'WORLD_MAP_FROM_OBSERVATORY, CONDITION_ALWAYS, OBSERVATORY_RETURN_X, 0, OBSERVATORY_RETURN_Z, FACING_WEST' in s
    assert 'SCENE_EXIT(WORLD_MAP_TO_OBSERVATORY, ObservatoryExterior, 1)' in s
    for macro, v in [('ICON_X',5528),('ICON_Z',3260),('RETURN_X',5480),('RETURN_Z',3288)]:
        assert f'#define OBSERVATORY_{macro} {v}\n' in s


def test_source_collision_and_optional_bypass():
    t = ExtendedTerrain(ROOT, block_rows=656)
    start, icon, ret, gate = (5416,3272), (5528,3260), (5480,3288), (5864,3400)
    for p in (start, icon, ret):
        assert t.clearance(*p, land, 8)
    walk = {(x,z) for x in range(5320,5961,4) for z in range(3192,3481,4) if t.clearance(x,z,land,4)}
    def reachable(radius):
        seen = {start}; q = deque([start])
        while q:
            x,z = q.popleft()
            for p in ((x+4,z),(x-4,z),(x,z+4),(x,z-4)):
                if p in walk and p not in seen and abs(p[0]-icon[0])+abs(p[1]-icon[1]) >= radius:
                    seen.add(p); q.append(p)
        return seen
    assert icon in reachable(0)
    # Conservative 28px combined reach (12px icon + 16px leader), not an emulator measurement.
    bypass = reachable(28)
    assert ret in bypass and gate in bypass
