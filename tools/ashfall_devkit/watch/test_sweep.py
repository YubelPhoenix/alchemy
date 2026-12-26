"""Regression tests for sweep reporting and worker cleanup. No ROM required."""
import importlib.util
import io
import signal
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


def load_checker():
    spec = importlib.util.spec_from_file_location('checker', Path(__file__).with_name('sweep.py'))
    checker = importlib.util.module_from_spec(spec)
    modules = dict(play=Mock(), story=SimpleNamespace(Story=type('Story', (), {}),
                                                       Stuck=type('Stuck', (Exception,), {})),
                   scenewatch=Mock(), waived=Mock())
    with patch.dict(sys.modules, modules), patch.object(sys, 'path', sys.path.copy()):
        spec.loader.exec_module(checker)
    return checker


class SweepTests(unittest.TestCase):
    def setUp(self):
        self.s = load_checker()
        self.s.story.Story.rowof = Mock(return_value=1)
        self.s.doorsteps = Mock(return_value=[(1, 1)])
        self.s.Visitor = Mock()
        self.s.Visitor.return_value.triggers.return_value = []
        self.s.KNOWN = Mock()
        self.s.KNOWN.read_text.return_value = '[]'

    def report(self, findings, count):
        pool = Mock()
        pool.return_value.__enter__ = Mock(return_value=pool)
        pool.return_value.__exit__ = Mock(return_value=False)
        pool.imap.return_value = [('LaidTable', (findings, count))]
        with patch('multiprocessing.Pool', pool), redirect_stdout(io.StringIO()) as output:
            result = self.s.main(['LaidTable', '--accept'])
        return result, output.getvalue()

    def simulate(self, size, result=True, **options):
        g = self.s.Visitor.return_value
        g.scene.return_value = 'LaidTable'
        g.me.return_value = SimpleNamespace(cell=(0, 0), x=24)
        g.things.return_value = [('talk', i, [(1, 0)]) for i in range(8, 8 + size)]
        g.do.return_value = result
        self.s.scenewatch.judge.return_value = []
        return self.s.visit('LaidTable', 'below', None, **options)

    def test_exact_limit_can_pass(self):
        self.assertEqual(self.simulate(70), ([], 70))

    def test_pending_interaction_at_limit_cannot_be_waived(self):
        findings, count = self.simulate(71)
        self.assertEqual(count, 70)
        status, text = self.report(findings, count)
        self.assertEqual(status, 1)
        self.assertIn('talk 78', text)
        self.s.waived.save.assert_not_called()

    def test_budget_expires_after_first_interaction(self):
        with patch.object(self.s, 'time') as clock:
            clock.monotonic.side_effect = [0, 0, 71]
            findings, count = self.simulate(2)
        self.assertEqual(count, 1)
        status, text = self.report(findings, count)
        self.assertEqual(status, 1)
        self.assertIn('time budget', text)

    def test_disappearing_npc_is_incomplete_even_after_a_success(self):
        self.s.Visitor.return_value.do.side_effect = [True, 'gone']
        findings, count = self.simulate(2)
        self.assertEqual(count, 2)
        status, text = self.report(findings, count)
        self.assertEqual(status, 1)
        self.assertIn('talk 9', text)
        self.assertIn('disappeared', text)
        self.s.waived.save.assert_not_called()

    def test_preexisting_waiver_cannot_hide_incomplete_coverage(self):
        self.s.KNOWN.read_text.return_value = '["LaidTable incomplete: missing"]'
        self.assertEqual(self.report([('incomplete', 'missing')], 1)[0], 1)

    def test_waived_no_door_still_fails(self):
        self.s.KNOWN.read_text.return_value = '["LaidTable starting: no door to stand beside"]'
        result, text = self.report([('starting', 'no door to stand beside')], 0)
        self.assertEqual(result, 1)
        self.assertIn('LOOK AT', text)
        self.s.waived.save.assert_not_called()

    def test_empty_selection_fails(self):
        self.s.ours = Mock(return_value=[])
        with redirect_stdout(io.StringIO()):
            self.assertEqual(self.s.main([]), 1)

    def test_empty_scene_without_diagnostics_fails(self):
        self.assertEqual(self.report([], 0)[0], 1)

    def test_ordinary_waiver_still_works(self):
        self.s.KNOWN.read_text.return_value = '["LaidTable talk 3: known"]'
        self.assertEqual(self.report([('talk 3', 'known')], 1)[0], 0)
        self.assertEqual(self.report([('talk 3', 'new')], 1)[0], 1)
        self.assertIn('LaidTable talk 3: new', self.s.waived.save.call_args.args[1])

    def test_later_entrances_still_run_after_failure(self):
        self.s.visit = Mock(side_effect=[([], 1), ([('starting', 'failed')], 0),
                                         ([], 2), self.s.NoMoreEntrances()])
        found, n = self.s.visit_all('Vale', 'early', None)
        self.assertEqual(n, 3)
        self.assertIn(('starting', 'entrance 2: failed'), found)
        self.assertEqual(self.report(found, n)[0], 1)
        self.s.waived.save.assert_not_called()

    def test_empty_first_entrance_can_be_followed_by_success(self):
        self.s.visit = Mock(side_effect=[([], 0), ([], 1), self.s.NoMoreEntrances()])
        self.assertEqual(self.s.visit_all('Vale', 'early', None), ([], 1))

    def test_setup_exception_preserves_previous_results(self):
        self.s.visit = Mock(side_effect=[([('talk 1', 'silent')], 1), RuntimeError('launch'),
                                         self.s.NoMoreEntrances()])
        found, n = self.s.visit_all('Vale', 'early', None)
        self.assertEqual(n, 1)
        self.assertIn(('talk 1', 'silent'), found)
        self.assertIn(('the check itself', 'entrance 2: RuntimeError: launch'), found)

    def test_alarm_restored_on_all_exits(self):
        previous = signal.getsignal(signal.SIGALRM)
        self.addCleanup(signal.signal, signal.SIGALRM, previous)
        self.addCleanup(signal.alarm, 0)
        self.s.doorsteps.return_value = []
        self.s.visit('Vale', 'early', None)
        self.assertEqual(signal.alarm(0), 0)
        self.assertEqual(signal.getsignal(signal.SIGALRM), previous)
        self.s.doorsteps.side_effect = SystemExit(2)
        self.s.job(('Vale', 'early', None))
        self.assertEqual(signal.alarm(0), 0)
        self.assertEqual(signal.getsignal(signal.SIGALRM), previous)

    def test_short_door_list_and_probe_cleanup(self):
        with self.assertRaises(self.s.NoMoreEntrances):
            self.s.visit('Vale', 'early', None, start=1, tried=set())
        self.s.Visitor.return_value.stop.assert_called_once()
        self.s.Visitor.return_value.triggers.side_effect = TimeoutError('probe')
        with self.assertRaises(TimeoutError):
            self.s.visit('Vale', 'early', None)
        self.assertEqual(self.s.Visitor.return_value.stop.call_count, 2)
        self.assertEqual(signal.alarm(0), 0)


if __name__ == '__main__':
    unittest.main()
