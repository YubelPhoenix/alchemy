"""Stateful Gaol navigation uses source copies, not permissive collision overrides."""
import json
from pathlib import Path
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import core
import entry_state
import traverse

ROOT = Path(__file__).resolve().parents[4]


def plan(open_gate):
    return dict(entry_state=entry_state.PROFILE, start=dict(
        scene='SceneId_GaolDetention', flags=['0xbd2'] + (['0xbd3'] if open_gate else []),
        clear=['0xbd6'] + ([] if open_gate else ['0xbd3'])))


class EntryStateTest(unittest.TestCase):
    def setUp(self):
        self.m = core.Map(ROOT, 'Field_FabGaolDetention')

    def test_default_untouched(self):
        original = list(self.m.cells)
        self.assertIsNone(entry_state.apply(self.m, {}))
        self.assertEqual(original, self.m.cells)

    def test_closed_and_open_routes(self):
        for opened in (False, True):
            m = core.Map(ROOT, 'Field_FabGaolDetention')
            original = list(m.cells)
            identity = entry_state.apply(m, plan(opened))
            self.assertEqual(identity, json.loads(json.dumps(identity)))  # resume identity stable
            for gx in (36, 37):
                for gz, direction in ((21, 'S'), (23, 'N')):
                    self.assertEqual(traverse.predict(m, {'from':[gx,gz], 'dir':direction})['enters'], opened)
                self.assertEqual(traverse.route_cells(m,(gx,21),(gx,23)) is not None, opened)
            # A desk and side walls must stay closed; state does not mutate neighbors.
            for x,z in ((6,28), (34,28), (35,6), (35,22), (38,22)):
                self.assertEqual(m.cell(x,z)['behavior'],255)
                self.assertEqual(m.cells[z*128+x],original[z*128+x])
            self.assertEqual(m.cells[40*128+62],original[40*128+62])

    def test_explicit_flag_contract(self):
        for mutate in (
            lambda p: p['start']['clear'].remove('0xbd6'),
            lambda p: p['start']['flags'].append('0xbd6'),
            lambda p: p['start']['clear'].append('0xbd2'),
            lambda p: p['start'].update(scene='SceneId_GaolServiceLower'),
            lambda p: p.update(entry_state='unknown'),
        ):
            p=plan(True); mutate(p)
            with self.assertRaises(ValueError): entry_state.apply(self.m,p)

    def test_copy_guards(self):
        for bad in ((127,0,2,1,0,0), (0,0,2,1,1,0), (0,0,0,1,5,5)):
            with self.assertRaises(ValueError):
                entry_state.apply_copy(self.m.cells,[bad],len(self.m.d['mt']),len(self.m.d['shapes']))
        with self.assertRaises(ValueError):
            entry_state.restore_runs('static void X(void) { Other(); }','X')

    def test_live_state_guard(self):
        model=entry_state.apply(self.m,plan(True))
        run=SimpleNamespace(scene_id=lambda s:123,snap=lambda ids:dict(scene=123,flags=model['flags']))
        self.assertTrue(entry_state.verify_live(run,model))
        run.snap=lambda ids:dict(scene=123, flags={'0xbd2':1,'0xbd3':0,'0xbd6':0})
        self.assertFalse(entry_state.verify_live(run,model))
        run.snap=lambda ids:dict(scene=124, flags=model['flags'])
        self.assertFalse(entry_state.verify_live(run,model))


if __name__ == '__main__':
    unittest.main()
