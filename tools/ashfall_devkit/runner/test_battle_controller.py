"""Battle-driver regression: controller-only simulation of readback and time."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from battle_controller import fight


class Session:
    def __init__(self):
        self.frames = 0
        self.keys = []
    def press(self, key, wait):
        self.keys.append(key)
        self.frames += round(wait * 60) + 7
    def frame(self, path):
        Path(path).touch()


class Reader:
    def __init__(self, session, exit_frame=150, result=1, stale=1):
        self.s = session
        self.exit_frame = exit_frame
        self.result = result
        self.stale = stale
    def scene(self):
        return 6 if self.s.frames >= self.exit_frame else 0x1fe
    def sequence_result(self):
        return self.result if self.scene() == 6 else self.stale
    def snapshot(self):
        # The heap becomes inactive before scene transition; that alone is
        # not enough to classify or end a field battle.
        if self.s.frames >= 100:
            return {'active': False}
        return {'active': True, 'formation': 2, 'sequence_result': self.stale,
                'party': [{'hp': 20}], 'enemies': [{'hp': 0 if self.s.frames >= 55 else 5}]}


class BattleControllerTest(unittest.TestCase):
    def run_battle(self, exit_frame=150, result=1, stale=1, budget=10):
        s = Session(); r = Reader(s, exit_frame, result, stale)
        with tempfile.TemporaryDirectory() as d, patch('battle_controller.menu_up', return_value=False):
            report = fight(s, r, Path(d), max_seconds=budget)
        return s, report
    def test_equal_result_requires_actual_field_return(self):
        s, r = self.run_battle()
        self.assertEqual(r['ending'], 'victory')
        self.assertEqual((r['result_before'], r['sequence_result']), (1, 1))
        self.assertEqual(r['return_scene'], 6)
        self.assertGreaterEqual(s.frames, 150)
        self.assertLess(s.frames, 220)  # no post-return A presses
    def test_stale_result_and_inactive_heap_not_victory(self):
        s, r = self.run_battle(exit_frame=999999, budget=4)
        self.assertEqual(r['ending'], 'timeout')
        self.assertNotIn('return_scene', r)
        self.assertLess(s.frames, 310)
    def test_conflicting_native_outcome_not_pass(self):
        _, r = self.run_battle(result=-1)
        self.assertEqual(r['ending'], 'inconsistent_result')

    def test_explicit_plan_uses_existing_command_selector(self):
        s = Session(); r = Reader(s, exit_frame=180)
        # Keep the mock menu open for the initial Fight and one member command.
        def command(session, entry):
            session.press('A', 0.6)
            return entry
        with tempfile.TemporaryDirectory() as d, patch('battle_controller.menu_up', side_effect=[True, True, False, False, False]), patch('battle_controller.choose', side_effect=command) as choose:
            # Keep the enemy alive until the first member has acted.
            def snapshot():
                return {'active': s.frames < 160, 'formation': 2, 'sequence_result': 1,
                        'party': [{'hp': 20}], 'enemies': [{'hp': 0 if s.frames >= 110 else 5}]}
            r.snapshot = snapshot
            result = fight(s, r, Path(d), max_seconds=10, plan=['psy:1'])
        self.assertEqual(result['ending'], 'victory')
        choose.assert_called_once_with(s, 'psy:1')
        self.assertEqual(result['commands'][0]['actual'], 'psy:1')
    def test_empty_plan_rejected(self):
        s = Session()
        with tempfile.TemporaryDirectory() as d, self.assertRaises(ValueError):
            fight(s, Reader(s), Path(d), plan=[])


if __name__ == '__main__': unittest.main()
