"""Host tests for the ADK ability generator; none of them write the repository."""
import copy, json, sys, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import adk

SPEC = adk.load_spec(HERE / 'specs/demo.json')


class Generator(unittest.TestCase):
    def setUp(self):
        self.files = adk.read_files()

    def test_demo_spec_matches_committed_source(self):
        out, ids = adk.generate(copy.deepcopy(SPEC), self.files)
        self.assertEqual(ids, {'cinder_spiral': 0x98, 'twin_pyre': 0x99})
        for k in out: self.assertEqual(out[k], self.files[k], f'{k} differs: run adk.py abilities generate')

    def test_new_ability_takes_next_free_row_and_keeps_old_ids(self):
        spec = copy.deepcopy(SPEC)
        spec['abilities'].append(dict(SPEC['abilities'][0], key='ember_veil', name='Ember Veil'))
        out, ids = adk.generate(spec, self.files)
        self.assertEqual((ids['cinder_spiral'], ids['twin_pyre'], ids['ember_veil']), (0x98, 0x99, 0x9a))
        self.assertIn('#define ABILITY_ADK_EMBER_VEIL 0x9a', out['header'])
        self.assertIn('// ADK:ember_veil', out['staging'])

    def test_second_summon_extends_count_and_order(self):
        spec = copy.deepcopy(SPEC)
        spec['summons'].append(dict(SPEC['summons'][0], key='tidal_gate', name='Tidal Gate',
                                    djinn={'mercury': 2, 'jupiter': 1}, tablet_flag='FLAG_TRET_DEFEATED'))
        out, _ = adk.generate(spec, self.files)
        self.assertIn('#define SUMMON_DEFINED_COUNT 18', out['header'])
        self.assertIn('ADK_SUMMON_ORDER_TAIL , 16, 17', out['header'])
        self.assertIn('.tabletFlag = FLAG_TRET_DEFEATED', out['summons'])
        self.assertIn('.djinnRequired = {0, 2, 0, 1}', out['summons'])

    def test_rejections(self):
        bad = [lambda s: s['abilities'][0].update(name='A name far too long here'),
               lambda s: s['abilities'][0].update(element='DARK'),
               lambda s: s['abilities'][0].update(animation='missing'),
               lambda s: s['summons'][0].update(djinn={}),
               lambda s: s['animations']['cinder_spiral'].update(hits=[500]),
               lambda s: s['animations']['cinder_spiral']['emitters'][0].update(size_old=40),
               lambda s: s['abilities'].pop()]  # an existing ADK id is never released
        for mutate in bad:
            spec = copy.deepcopy(SPEC); mutate(spec)
            with self.assertRaises(adk.SpecError): adk.generate(spec, self.files)

    def test_write_all_restores_on_failure(self):
        tmp = HERE / '_adk_probe.txt'; tmp.write_text('original')
        class Boom(dict):
            def items(self): yield (tmp, 'changed'); raise OSError('disk full')
        try:
            with self.assertRaises(OSError): adk.write_all(Boom({tmp: 'changed'}))
            self.assertEqual(tmp.read_text(), 'original')
        finally:
            tmp.unlink(missing_ok=True)


if __name__ == '__main__':
    unittest.main()
