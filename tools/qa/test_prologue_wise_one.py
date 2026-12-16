"""The prologue's Wise One and Lost Age Jenna: art, registration and scope. Static; the fight itself was played natively."""
import re, subprocess, sys, unittest
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
TBS, TLA = ROOT / 'games/tbs/src', ROOT / 'games/tla/src'


class PrologueWiseOne(unittest.TestCase):
    def test_sheet_is_built_from_the_field_sprite(self):
        run = subprocess.run([sys.executable, str(ROOT / 'tools/dark_story/build_wise_one_battle.py'), '--check'])
        self.assertEqual(run.returncode, 0)

    def test_frames_and_palette(self):
        shared = Image.open(TBS / 'graphics/sprite/spr_252.png').getpalette()[:672]
        for image, script in (('monster/wise_one.png', 512), ('sprite/spr_513.png', 513)):
            with Image.open(TBS / 'graphics' / image) as im:
                self.assertEqual(im.getpalette()[:672], shared)
                self.assertLessEqual(max(im.tobytes()), 223)
                frames = im.height // im.width
            used = [int(n) for n in re.findall(r'\bframe (\d+)', (TBS / f'graphics/sprite/spr_{script}.tsv').read_text())]
            self.assertTrue(all(n % 2 == 0 and n + 1 < frames for n in used))     # front and side pairs

    def test_jenna_is_the_lost_age_original(self):
        for end in ('png', 'tsv'):
            self.assertEqual((TLA / f'graphics/sprite/spr_513.{end}').read_bytes(),
                             (TBS / f'graphics/sprite/spr_513.{end}').read_bytes())

    def test_registered_in_every_edition(self):
        for edition in ('sprites', 'spriteja', 'spriteit'):
            rows = [r.split('\t')[0] for r in (TBS / f'graphics/sprite/{edition}.tsv').read_text().splitlines()[1:]]
            self.assertEqual(rows[512:514], ['SPR_512', 'SPR_513'])
        self.assertIn('ResourceId_WiseOneSprites, 512', (TBS / 'system/resource/animdata.s').read_text())

    def test_only_the_prologue_formation_changes_jenna(self):
        place = (TBS / 'battle/battle/placement.c').read_text()
        self.assertRegex(place, r'formation == FORMATION_ANOTHER_VALE\s+\? SPRITE_PROLOGUE_JENNA\s+: BATTLE_CHARACTER\(JENNA\)')

    def test_aja_renderer_untouched(self):
        self.assertIn('#define ASHFALL_AJA_HD 0', (ROOT / 'games/tbs/include/ashfall_aja_hd.h').read_text())


if __name__ == '__main__':
    unittest.main()
