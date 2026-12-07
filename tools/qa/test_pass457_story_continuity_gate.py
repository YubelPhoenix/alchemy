"""Pin the clarified canon and its current source anchors; static only."""
import json
import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa'))
import continuity_validator as cv

class StoryContinuityGate(unittest.TestCase):
    def test_latest_ash_jenna_canon(self):
        registry = json.loads(cv.REGISTRY.read_text())
        a = next(c for c in registry['original_characters'] if c['id'] == 'ash-jenna')
        self.assertIn('permanent optional superboss location', a['protected'][0])
        self.assertNotIn('stays in Vale (author decision)', a['protected'])
        self.assertTrue(a['approved_change'])
    def test_vale_anchor_and_suhalla_ordinary_encounter(self):
        scenes = ROOT / 'games/tbs/src/scene'
        vale = (scenes / 'vale.c').read_text()
        self.assertTrue(cv.ash_jenna_vale_anchor_present(vale))
        self.assertFalse(cv.ash_jenna_vale_anchor_present(vale.replace('EVENT(Vale_TalkToAshJenna)', 'EVENT(Unrelated)')))
        self.assertFalse(cv.ash_jenna_vale_anchor_present(vale.replace('&SceneId_Vale, VALE_FROM_ASH_JENNA', '&SceneId_SuhallaGate, VALE_FROM_ASH_JENNA')))
        gate = (scenes / 'suhalla_gate.c').read_text()
        self.assertIn('SuhallaGate_TalkToAshJenna', gate)
        self.assertIn('FLAG_DARK_ASH_GATE_PENDING', gate)
        self.assertIn('gFieldWork->encounter == 387', gate)
    def test_imil_recovery_flags(self):
        scene = (ROOT / 'games/tbs/src/scene/imil.c').read_text()
        for actor, message in [('ACTOR_GREETING_BOY','MsgImilImilWillBeFineDiseaseIs'),('ACTOR_INN_ATTENDANT','MsgImilThankGoodnessTheTownIsBack'),('ACTOR_OLD_MAN','MsgImilNowMiaCanLeaveTheVillage')]:
            lines = [l for l in scene.splitlines() if actor + ', CONDITION_ALWAYS, MSGNO(' + message + ')' in l]
            self.assertEqual(len(lines), 1)
            # The earlier inverted flag branch remains present (pre-Mercury).
            self.assertIn(actor + ', FLAG_SATUROS_BEATEN_AT_MERCURY,', scene)
    def test_protected_empyror_line_still_reviewed(self):
        hits = cv.rule_hits('MsgMysteryEnragedContinuation', "???: of the Empyror's light.", [])
        self.assertIn('empyror', [rule for rule, _ in hits])

if __name__ == '__main__': unittest.main()
