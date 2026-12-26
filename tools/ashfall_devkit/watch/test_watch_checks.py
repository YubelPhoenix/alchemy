"""Run the production checkers with simulated emulator and process inputs."""
import importlib.util
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch


def module(name, **imports):
    path = Path(__file__).with_name(name + '.py')
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    play = NS(Game=object, HeadlessSession=object, ROOT=path.parent, SCENES=[], FLAGS={})
    with patch.dict(sys.modules, dict(play=play, waived=Mock(), **imports)), \
            patch.object(sys, 'path', sys.path.copy()):
        spec.loader.exec_module(obj)
    return obj


class InteractionTests(unittest.TestCase):
    def setUp(self):
        core = module('story')
        self.core = core
        self.sweep = module('sweep', story=core, scenewatch=NS(judge=lambda film: []))
        g = self.g = core.Story.__new__(core.Story)
        g.scene = Mock(return_value='Vale')
        g.me = lambda: NS(cell=(0, 0), x=0, z=0)
        g.person = lambda n: NS(seen=True, cell=(1, 0), x=16, z=0)
        g.ground = Mock()
        g.paths = lambda *args: {(0, 0): None}
        g.blocked = set
        g.triggers = list
        g.marks = bytes
        g.field = lambda: 1
        g.busy = lambda: False
        g.through = set()
        g.hold = g.advance = g.press = g.save_state = g.load_state = Mock()
        g.windows = lambda: 0
        g.free = g.moves = lambda: True
        g.box = lambda: None
        g.speaker = lambda: -1
        g.walk = Mock(return_value=True)

    def attempt(self, kind):
        g = self.g
        g.things = lambda *args: [(kind, 8, [(0, 0)])]
        return self.sweep.interact(g, 'Vale', None, 10, 10, self.sweep.time.monotonic(), None)

    def test_interrupted_interaction_does_not_pass(self):
        for kind in ('talk', 'look', 'exit', 'step'):
            with self.subTest(kind=kind):
                self.g.walk.return_value = 'event'
                self.assertIn('incomplete', dict(self.attempt(kind)[0]))
        self.assertFalse(self.g.through)

    def test_blocked_tile_does_not_count_as_traversed(self):
        self.g.walk.return_value = False
        for kind in ('exit', 'step'):
            self.assertTrue(any('cannot be reached' in msg for _, msg in self.attempt(kind)[0]))
        self.assertFalse(self.g.through)

    def test_inactive_exit_and_floor_trigger(self):
        for kind in ('exit', 'step'):
            self.assertIn('incomplete', dict(self.attempt(kind)[0]))
        self.assertFalse(self.g.through)

    def configure_exit(self):
        self.core.play.SAVEBLOCK = 0x02000240
        self.core.play.SCENES = ['Vale', 'Vault']
        self.g.triggers = lambda: [(1, 8, 3)]
        self.g.rd = lambda addr, size: bytes([4, 0])
        self.core.exit_tables = lambda root: {'Vale': [[(3, 'Vault', 4, None)]]}

    def test_exit_on_final_approach(self):
        self.configure_exit()
        def walk(cells):
            self.g.walk_target = cells[0]
            self.g.scene.return_value = 'Vault'
            return 'event'
        self.g.walk.side_effect = walk
        self.assertIs(self.g.do(('exit', 8, [(0, 0)])), True)

    def test_neighbor_event_cannot_satisfy_target(self):
        for kind in ('exit', 'step'):
            self.setUp()
            self.configure_exit()
            def drift(*args):
                self.g.me = lambda: NS(cell=(1, 0))
                self.g.busy = lambda: True
                if kind == 'exit':
                    self.g.scene.return_value = 'Other'
            self.g.hold = drift
            self.assertIn('incomplete', dict(self.attempt(kind)[0]))
            self.assertFalse(self.g.through)

    def test_wrong_destination_and_entrance(self):
        self.configure_exit()
        for dest, slot in [('Other', 4), ('Vault', 5)]:
            self.g.scene.return_value = 'Vale'
            def enter(cells):
                self.g.walk_target = cells[0]
                self.g.scene.return_value = dest
                self.g.rd = lambda addr, size: bytes([slot, 0])
                return 'event'
            self.g.walk.side_effect = enter
            result = self.g.do(('exit', 8, [(0, 0)]))
            self.assertIn('wrong exit', str(result))

    def test_unresolved_exit_cannot_pass(self):
        def enter(cells):
            self.g.walk_target = cells[0]
            self.g.scene.return_value = 'Vault'
            return 'event'
        self.g.walk.side_effect = enter
        self.assertIsNot(self.g.do(('exit', 8, [(0, 0)])), True)

    def test_conditional_exit_table(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / 'games/tbs'
            (base / 'src/scene').mkdir(parents=True)
            (base / 'include').mkdir()
            (base / 'include/scene_exits.h').write_text('enum { DOOR = 3, FROM_VALE = 4 };')
            (base / 'src/scene/test.inc').write_text(
                'SCENE_EXITS(Vale), SCENE_EXIT_UNLESS(DOOR, Vault, FROM_VALE, FLAG_TEST),'
                'SCENE_EXIT(3, Other, 2), SCENE_EXITS_END')
            self.core.play.ROOT = Path(tmp)
            self.core.play.SCENES = ['Vale', 'Vault', 'Other']
            self.core.play.FLAGS = {'FLAG_TEST': 43}
            self.g.triggers = lambda: [(1, 8, 3)]
            self.g.flag = lambda n: False
            self.assertEqual(self.core.expected_exit(self.g, 'Vale', 8), ('Vault', 4))
            self.g.flag = lambda n: True
            self.assertEqual(self.core.expected_exit(self.g, 'Vale', 8), ('Other', 2))

    def test_floor_event_on_requested_cell(self):
        def walk(cells):
            self.g.walk_target = cells[0]
            return 'event'
        self.g.walk.side_effect = walk
        self.assertEqual(self.attempt('step'), ([], 1))
        self.assertIn(('Vale', 8), self.g.through)

    def test_examine_needs_a_response(self):
        self.g.ground.return_value.cell.return_value = {'behavior': 8}
        self.assertIn('incomplete', dict(self.attempt('look')[0]))
        self.g.box = lambda: (0, 0, 160, 40)
        self.assertEqual(self.attempt('look'), ([], 1))

    def test_area_title_is_not_speech(self):
        self.g.windows = lambda: 1
        self.assertEqual(self.g.do(('talk', 8, [(0, 0)])), 'silent')

    def test_message_must_come_from_target(self):
        self.g.box = lambda: (0, 0, 160, 40)
        self.g.speaker = lambda: 9
        self.assertNotEqual(self.g.do(('talk', 8, [(0, 0)])), True)
        self.g.speaker = lambda: 8
        self.assertIs(self.g.do(('talk', 8, [(0, 0)])), True)


class SaveTests(unittest.TestCase):
    def setUp(self):
        self.saves = module('oldsaves')

    def test_no_files(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, ASHFALL_SAVES=folder):
            self.assertEqual(self.saves.main([]), 1)

    def test_motion(self):
        g = Mock()
        g.field.return_value = True
        g.busy.return_value = g.windows.return_value = False
        g.scene.return_value = 'Vale'
        actor = NS(id=8, seen=True, x=0, z=0)
        g.people.side_effect = lambda: [NS(**vars(actor))]
        g.person.side_effect = lambda slot: actor
        g.hold.side_effect = lambda keys, frames: setattr(actor, 'x', actor.x + (4 if keys[0] == 'RIGHT' else -4))
        fake = NS(Game=NS(__new__=lambda cls: g), HeadlessSession=NS(__init__=Mock()), ROM=None)
        g.stop.side_effect = lambda: g.tmp.cleanup()
        with patch.object(self.saves, 'play', fake):
            self.assertFalse(self.saves.opens('npc.sav')[0])
            actor.id = 0
            self.assertTrue(self.saves.opens('moving.sav')[0])
            g.hold.side_effect = None
            self.assertFalse(self.saves.opens('stuck.sav')[0])
            def drift(*args):
                actor.x += 4
                actor.z += 4
            g.advance.side_effect = drift
            self.assertFalse(self.saves.opens('scripted.sav')[0])


class BalanceTests(unittest.TestCase):
    def test_unknown_fight(self):
        b = module('balance')
        with patch.object(b.subprocess, 'run') as run:
            self.assertEqual(b.main(['unknown-fight']), 1)
            run.assert_not_called()

    def test_partial_output(self):
        b = module('balance')
        with patch.object(b.subprocess, 'run') as run:
            run.return_value = NS(returncode=1, stdout='19 5 10.0 10.0% 20.0%', stderr='error')
            self.assertEqual(b.main(['Jezera']), 1)
            b.FIGHTS = [('Jezera', 430, 19)]
            self.assertEqual(b.main(['--accept']), 1)
            b.waived.save.assert_not_called()
            run.return_value.returncode = 0
            self.assertEqual(b.main(['Jezera']), 0)


class FlagTests(unittest.TestCase):
    def test_flag_variants(self):
        sweep = NS(STAGES={}, visit=Mock())
        f = module('storyflags', story=Mock(), sweep=sweep)
        f.plan = lambda: [('Vale', None), ('Vale', 'FLAG_TEST')]
        pool = Mock()
        pool.return_value.__enter__ = Mock(return_value=pool)
        pool.return_value.__exit__ = Mock(return_value=False)
        pool.imap.side_effect = lambda func, tasks, size: map(func, tasks)
        stuck = [('talk 8', 'never ends: blocked')]
        blocked = [('talk 8', 'cannot be reached though the ground says so')]
        with patch('multiprocessing.Pool', pool), redirect_stdout(io.StringIO()):
            for results, status in [
                    ([([], 1), ([], 0)], 1),
                    ([([], 1), (blocked, 1)], 1),
                    ([(blocked, 1), (blocked, 1)], 1),
                    ([(stuck, 1), (stuck, 1)], 1),
                    ([([], 1), ([], 1)], 0)]:
                with self.subTest(results=results):
                    sweep.visit.side_effect = results
                    self.assertEqual(f.main(['Vale']), status)
            self.assertEqual(f.main(['Unknown']), 1)


if __name__ == '__main__':
    unittest.main()
