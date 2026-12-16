"""Pin the Karagol duty edits against the vanilla catalogue and unchanged event code."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/dark_story'))
from verify_effective_catalogue import parse_catalogue
from dark_story_rewrite import validate, load_replacements

class KaragolDuty(unittest.TestCase):
    def test_registered_original_replacements(self):
        current = parse_catalogue((ROOT / 'games/tbs/text/en.po').read_text())[0]
        # Original vanilla catalogue does not contain the later historical null slot.
        from dark_story_rewrite import decode_msgstr
        import re
        baseline = subprocess.check_output(['git', 'show', '09c1b067e4:games/tbs/text/en.po'], cwd=ROOT, text=True)
        original = {int(m[1]): decode_msgstr(b) for b in re.split(r'\n\s*\n', baseline) if (m := re.search(r'^msgid "([0-9]{5})"$', b, re.M))}
        rows = load_replacements([ROOT / 'tools/dark_story/phase457_karagol_duty.tsv'])
        manifest = {r['id']: r for r in json.loads((ROOT / 'docs/ashfall-pass457-vanilla-revisions.json').read_text())['replacements']}
        self.assertEqual(len(rows), 31)
        for key,(ctx,text) in rows.items():
            with self.subTest(key=key):
                self.assertEqual(current[int(key)], (ctx,text))
                self.assertEqual(original[int(key)], manifest[key]['original'])
                self.assertNotEqual(text, original[int(key)])
                validate(key, original[int(key)], text)
    def test_gameplay_hints_and_uncertainty(self):
        current = parse_catalogue((ROOT / 'games/tbs/text/en.po').read_text())[0]
        self.assertIn('superstition', current[7493][1])
        self.assertIn('belowdecks', current[7606][1])
        self.assertIn('until we find it', current[7624][1])
        self.assertIn('might', current[7665][1])
        self.assertIn('balance', current[7733][1])
        self.assertIn('Uneven teams slow', current[7734][1])
        self.assertIn('hurt', current[7794][1])
        self.assertIn('take his place', current[7798][1])
        for key in (7644,7663,7681,7795):
            self.assertTrue(current[key][1].endswith('{end_now}'))
    def test_original_scene_cursor_and_choice_logic_retained(self):
        # Compare these actual event units to the recovered integration head;
        # no new flag, speaker, choice, battle or event-message cursor changes.
        for path in ('games/tbs/src/scene/tolbi_ship_deck.c','games/tbs/src/scene/ship_rooms.c','games/tbs/src/scene/tolbi_ship_mast.c','games/tbs/src/scene/kalay_tolbi_docks.c'):
            prior = subprocess.check_output(['git','show',f'c7bdd3a889:{path}'],cwd=ROOT)
            self.assertEqual((ROOT / path).read_bytes(),prior)

if __name__ == '__main__': unittest.main()
