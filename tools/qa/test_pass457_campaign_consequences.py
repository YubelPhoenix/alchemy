"""Check baseline replacements, guarded civilian reactions and canon registration."""
import json
from pathlib import Path
import subprocess
import sys
import re
import unittest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from dark_story_rewrite import decode_msgstr, validate


def entries(text):
    out = {}
    for block in re.split(r'\n\s*\n', text):
        match = re.search(r'^msgctxt "([^"\n]+)"\nmsgid "([0-9]{5})"$', block, re.M)
        if match:
            out[match[2]] = (match[1], decode_msgstr(block))
    return out


class CampaignConsequences(unittest.TestCase):
    def test_exact_vanilla_baseline_and_registration(self):
        baseline = entries(subprocess.check_output(['git', 'show', '09c1b067e4:games/tbs/text/en.po'], cwd=ROOT, text=True))
        current = entries((ROOT / 'games/tbs/text/en.po').read_text())
        manifest = json.loads((ROOT / 'docs/ashfall-pass457-vanilla-revisions.json').read_text())
        rows = {r['id']: r for r in manifest['replacements']}
        for key in ('03618', '08222', '09858'):
            ctx, text = current[key]
            self.assertEqual(baseline[key], (ctx, rows[key]['original']))
            self.assertEqual(text, rows[key]['revised'].replace('\n', r'\n'))
            self.assertNotEqual(current[key], baseline[key])
            validate(key, baseline[key][1], text)
        for key in ('12694', '12695', '12696'):
            self.assertIn(key, {a['id'] for a in manifest['additions']})
            self.assertNotIn(key, baseline)
            validate(key, current[key][1], current[key][1])
        for hint in ('Venus Lighthouse', 'power within', 'eyes of truth', 'not the beginning', 'distant lands'):
            self.assertIn(hint, current['09858'][1].replace(r'\n',' '))

    def test_reaction_priority_and_privacy(self):
        s = (ROOT / 'games/tbs/src/scene/gaol.c').read_text()
        for kind, after, before in [('TRIGGER_TALK','MsgWeyardBlackmereRationReportPorter','MsgWeyardBlackmereRationPorter'),('PSYNERGY_ON_ACTOR(ABILITY_MIND_READ)','MsgWeyardBlackmereRationReportThought','MsgWeyardBlackmereRationPorterThought')]:
            guarded = f'{kind},ACTOR_FIRST_PLACED+2,IF_FLAG_SET(FLAG_GAOL_REPORT_SHARED),' + ('EVENT(BlackmereYardTally)' if kind == 'TRIGGER_TALK' else f'MSGNO({after})')
            if kind == 'TRIGGER_TALK':
                self.assertIn(f'BlackmereSay(ACTOR_FIRST_PLACED+2,{after});',s)
            fallback = f'{kind},ACTOR_FIRST_PLACED+2,CONDITION_ALWAYS,MSGNO({before})'
            self.assertLess(s.index(guarded),s.index(fallback))
        l = (ROOT / 'games/tbs/src/scene/lalivero.c').read_text().split('struct Trigger gLaliveroTriggersAfterLighthouse[]')[1]
        a = 'ACTOR_VILLAGER_BLAMING_TOLBI, IF_FLAG_SET(FLAG_WEYARD_LALIVERO_ORDER_REVOKED), MSGNO(MsgWeyardLaliveroGrainWitnessMind)'
        b = 'ACTOR_VILLAGER_BLAMING_TOLBI, CONDITION_ALWAYS, MSGNO(MsgLaliveroVenusLighthouseHasBeenTheSymbol)'
        self.assertLess(l.index(a), l.index(b))
        self.assertIn('FLAG_LALIVERO_WHARF_OPEN',l)

    def test_canon_registration(self):
        reg = json.loads((ROOT / 'docs/ashfall-canon-registry.json').read_text())
        rows = {r['id']: r for r in reg['original_characters']}
        canon = (ROOT / reg['canon_document']).read_text()
        self.assertEqual(len(rows),6)
        self.assertEqual(rows['aja']['canon_heading'],'### Aja')
        self.assertIn('### Aja',canon)
        for k in ('aja','ash-jenna','heart','mystery'):
            self.assertTrue(rows[k]['approved_change'])
        self.assertIn('missing one horn', canon)
        self.assertIn('optional superboss location only',canon)
        self.assertIn('among the most powerful people',canon)
