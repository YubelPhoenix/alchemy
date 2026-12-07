"""Pin the Vault trust edits against the vanilla catalogue and unchanged event code."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/dark_story'))
from verify_effective_catalogue import parse_catalogue
from dark_story_rewrite import validate, load_replacements

class VaultTrust(unittest.TestCase):
    def test_registered_original_replacements(self):
        current = parse_catalogue((ROOT / 'games/tbs/text/en.po').read_text())[0]
        # Original vanilla catalogue does not contain the later historical null slot.
        from dark_story_rewrite import decode_msgstr
        import re
        baseline = subprocess.check_output(['git', 'show', '09c1b067e4:games/tbs/text/en.po'], cwd=ROOT, text=True)
        original = {int(m[1]): decode_msgstr(b) for b in re.split(r'\n\s*\n', baseline) if (m := re.search(r'^msgid "([0-9]{5})"$', b, re.M))}
        rows = load_replacements([ROOT / 'tools/dark_story/phase457_vault_trust.tsv'])
        manifest = {r['id']: r for r in json.loads((ROOT / 'docs/ashfall-pass457-vanilla-revisions.json').read_text())['replacements']}
        self.assertEqual(len(rows), 18)
        for key,(ctx,text) in rows.items():
            with self.subTest(key=key):
                self.assertEqual(current[int(key)], (ctx,text))
                self.assertEqual(original[int(key)], manifest[key]['original'])
                self.assertNotEqual(text, original[int(key)])
                validate(key, original[int(key)], text)
    def test_promise_and_breach(self):
        current = parse_catalogue((ROOT / 'games/tbs/text/en.po').read_text())[0]
        self.assertIn('without asking',current[4723][1])
        self.assertIn('promised not to',current[4847][1])
        self.assertTrue(current[4847][1].endswith('{end_now}'))
        self.assertIn("I'm sorry",current[4894][1])
        self.assertTrue(current[4897][1].endswith('{end_now}'))
        self.assertIn('ransom from Kalay',current[4881][1])
    def test_original_scene_cursor_and_choice_logic_retained(self):
        # Compare these two actual event units to the recovered integration head;
        # no new flag, speaker, choice, battle or event-message cursor changes.
        for path in ('games/tbs/src/scene/log_rooms_a.c','games/tbs/src/scene/vault.c'):
            prior = subprocess.check_output(['git','show',f'a8c1685534:{path}'],cwd=ROOT)
            self.assertEqual((ROOT / path).read_bytes(),prior)

if __name__ == '__main__': unittest.main()
