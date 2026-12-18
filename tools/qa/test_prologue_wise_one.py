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
            directions = 5 if script == 512 else 2
            self.assertTrue(all(n % directions == 0 and n + directions - 1 < frames for n in used))

    def test_jenna_uses_original_lost_age_body_and_matching_sword(self):
        # The prologue has a fixed light blade. Compose the matching native
        # TLA layer rather than attaching the incompatible TBS weapon poses.
        with Image.open(TLA / 'graphics/sprite/spr_513.png') as body, \
             Image.open(TLA / 'graphics/sprite/spr_516.png') as sword, \
             Image.open(TBS / 'graphics/sprite/spr_513.png') as actual:
            self.assertEqual(body.size, sword.size)
            self.assertEqual(body.size, actual.size)
            self.assertEqual(body.getpalette(), sword.getpalette())
            self.assertEqual(body.getpalette(), actual.getpalette())
            self.assertEqual(actual.tobytes(), bytes(w or b for b, w in
                             zip(body.tobytes(), sword.tobytes())))
        self.assertEqual((TLA / 'graphics/sprite/spr_513.tsv').read_bytes(),
                         (TBS / 'graphics/sprite/spr_513.tsv').read_bytes())

    def test_registered_in_every_edition(self):
        for edition in ('sprites', 'spriteja', 'spriteit'):
            rows = [r.split('\t')[0] for r in (TBS / f'graphics/sprite/{edition}.tsv').read_text().splitlines()[1:]]
            self.assertEqual(rows[512:514], ['SPR_512', 'SPR_513'])
            row = (TBS / f'graphics/sprite/{edition}.tsv').read_text().splitlines()[513].split('\t')
            self.assertEqual(row[4], '5')
        self.assertIn('ResourceId_WiseOneSprites, 512', (TBS / 'system/resource/animdata.s').read_text())

    def test_only_the_prologue_formation_changes_jenna(self):
        place = (TBS / 'battle/battle/placement.c').read_text()
        self.assertRegex(place, r'formation == FORMATION_ANOTHER_VALE\s+\? SPRITE_PROLOGUE_JENNA\s+: BATTLE_CHARACTER\(JENNA\)')

    def test_eye_stays_open_during_every_live_battle_phase(self):
        src = (TBS / 'battle/battle/objects.c').read_text()
        branch = src.split("// Keep the Wise One's eye open", 1)[1].split('Actor_SelectAnimationFar', 1)[0]
        self.assertNotIn('WISE_ONE_POSE_NARROWED', branch)
        self.assertIn('else if (unit->hp * 3 < unit->hpMax * 2)\n      pose = WISE_ONE_POSE_FACING;', branch)
        self.assertIn('else\n      pose = WISE_ONE_POSE_WATCHING;', branch)
        anim = (TBS / 'graphics/sprite/spr_512.tsv').read_text().splitlines()
        self.assertEqual(set(re.findall(r'frame (\d+)', anim[1])), {'0', '5', '10'})
        self.assertEqual(set(re.findall(r'frame (\d+)', anim[3])), {'5'})
        self.assertIn('frame 20', anim[7])

    def test_wise_one_native_five_direction_groups(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('wise_art', ROOT / 'tools/dark_story/build_wise_one_battle.py')
        art = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(art)
        self.assertEqual([list(group) for group, _ in art.POSES[:5]],
                         [list(range(5)), list(range(5)), list(range(5)),
                          list(range(5, 10)), list(range(10, 15))])
        sheet = art.build()
        for base in (0, 5, 10, 15, 20):
            frames = [sheet.crop((0, (base + i)*64, 64, (base + i + 1)*64)).tobytes() for i in range(5)]
            self.assertEqual(len(set(frames)), 5)

    def test_aja_renderer_untouched(self):
        self.assertIn('#define ASHFALL_AJA_HD 0', (ROOT / 'games/tbs/include/ashfall_aja_hd.h').read_text())


if __name__ == '__main__':
    unittest.main()
