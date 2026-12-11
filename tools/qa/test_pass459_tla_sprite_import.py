"""Static source and frame contract for the first approved TLA import."""
from pathlib import Path
import re
import unittest
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
TBS = ROOT / 'games/tbs/src/graphics'
TLA = ROOT / 'games/tla/src/graphics'
ASSETS = ((131, 498, None), (548, 505, 'treant'), (540, 506, 'man_eater'),
          (552, 507, 'mummy'), (539, 508, 'skull_mage'))
# Ground anchors re-measured for the TBS battle (docs/ashfall-enemy-battle-alignment.md): metadata column -> value.
# The Skull Mage's art has no empty row under its feet, so TLA's adjust_y 4 stood it 4 rows below its spot.
GROUND_ANCHORS = {508: {5: '2'}}


def rows(path):
    return {r[0]: r[1:] for r in (line.split('\t') for line in path.read_text().splitlines())}


class TlaSpriteImport(unittest.TestCase):
    def test_exact_native_source(self):
        for source, dest, monster in ASSETS:
            if monster:
                src, dst = TLA / 'monster' / f'{monster}.png', TBS / 'monster' / f'tla_{monster}.png'
            else:
                src, dst = TLA / 'sprite' / f'spr_{source:03}.png', TBS / 'sprite' / f'spr_{dest:03}.png'
            self.assertEqual(src.read_bytes(), dst.read_bytes())
            self.assertEqual((TLA / 'sprite' / f'spr_{source:03}.tsv').read_bytes(),
                             (TBS / 'sprite' / f'spr_{dest:03}.tsv').read_bytes())

    def test_palette_frame_bounds(self):
        palette = Image.open(ROOT / 'games/tbs/src/system/memory/basic.png').getpalette()[:672]
        for _, dest, monster in ASSETS:
            path = TBS / 'monster' / f'tla_{monster}.png' if monster else TBS / 'sprite' / f'spr_{dest:03}.png'
            with Image.open(path) as im:
                self.assertEqual(im.mode, 'P')
                self.assertEqual(im.getpalette()[:672], palette)
                self.assertLessEqual(max(im.tobytes()), 223)
                frame_count = im.height // im.width
                script = (TBS / 'sprite' / f'spr_{dest:03}.tsv').read_text()
                self.assertLess(max(map(int, re.findall(r'\bframe (\d+)', script))), frame_count)

    def test_registration_all_editions(self):
        source = rows(TLA / 'sprite/sprites.tsv')
        layout = (TBS / 'sprite/layout.tsv').read_text().splitlines()
        for edition in ('sprites', 'spriteja', 'spriteit'):
            dest = rows(TBS / 'sprite' / f'{edition}.tsv')
            for i, j, monster in ASSETS:
                a, b = source[f'SPR_{i:03}'], dest[f'SPR_{j:03}']
                expected = list(a[:8])
                for column, value in GROUND_ANCHORS.get(j, {}).items():
                    expected[column] = value
                self.assertEqual(expected, b[:8])
                self.assertEqual(b[8], '0' if monster else a[8])
                self.assertEqual(b[9], '-' if monster else f'SPR_{j:03}')
                self.assertEqual(b[10], f'SPR_{j:03}')
                self.assertEqual(layout.count(f'SPR_{j:03}'), 1)

    def test_battle_cache_bindings(self):
        resource = ROOT / 'games/tbs/src/system/resource'
        cache = (resource / 'animdata.s').read_text()
        directory = (resource / 'directory.s').read_text()
        for name, number in [('Treant',505), ('ManEater',506), ('Mummy',507), ('SkullMage',508)]:
            self.assertEqual(cache.count(f'ResourceId_Tla{name}Sprites, {number}'), 1)
            self.assertIn(f'resource Tla{name}Sprites, Monster_Tla{name}Sprites', directory)
        battle = (ROOT / 'games/tbs/src/battle/battle_sprites.c').read_text()
        for name, number in [('Rot Creeper',506), ('Root Warden',505)]:
            entry = battle.split(f': {name}, TLA ',1)[1].split('},',1)[0]
            self.assertIn(f'.animation = {number}', entry)
            self.assertNotIn('.isSmall = 1', entry)

    def test_retired_prologue_actor_absent(self):
        scene = (ROOT / 'games/tbs/src/scene/vale_stormy_night.c').read_text()
        for name in ('ACTOR_HOODED_FIGURE','SPRITE_GAROH_HOODED_FIGURE','SPRITE_TLA_GAROH_VILLAGER'):
            self.assertNotIn(name, scene)
        self.assertIn('GameFlag_Set(FLAG_VALE_STORM_SENT_TO_PLAZA);', scene)
        self.assertIn('GameFlag_Set(FLAG_VALE_ISAACS_DOOR_OPEN);', scene)
        # Original boulder rescue actors and dynamically placed elder table retained.
        self.assertIn('Event_CallWithLastActiveActorId(gValeStormyNight_BoulderWatchers);', scene)

if __name__ == '__main__':
    unittest.main()
