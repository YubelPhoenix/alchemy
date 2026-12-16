"""integration_check on a throwaway repository: clean merge, conflict, shared paths."""
import os, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import integration_check as ic


def sh(*a, cwd):
    return subprocess.run(a, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class IntegrationCheck(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.old = os.getcwd(); os.chdir(self.d)
        sh('git', 'init', '-q', '-b', 'main', cwd=self.d)
        sh('git', 'config', 'user.email', 't@t', cwd=self.d); sh('git', 'config', 'user.name', 't', cwd=self.d)
        self.write({'shared.txt': 'a\nb\nc\nd\ne\n', 'main_only.txt': '1\n', 'cand_only.txt': '1\n'})
        self.base = self.commit('base')

    def tearDown(self): os.chdir(self.old)

    def write(self, files):
        for k, v in files.items(): Path(self.d, k).write_text(v)

    def commit(self, msg):
        sh('git', 'add', '-A', cwd=self.d); sh('git', 'commit', '-q', '-m', msg, cwd=self.d)
        return sh('git', 'rev-parse', 'HEAD', cwd=self.d)

    def branches(self, main_shared, cand_shared):
        self.write({'main_only.txt': '2\n', 'shared.txt': main_shared}); m = self.commit('main')
        sh('git', 'checkout', '-q', self.base, cwd=self.d)
        self.write({'cand_only.txt': '2\n', 'shared.txt': cand_shared}); c = self.commit('cand')
        return m, c

    def test_clean_merge_keeps_both(self):
        m, c = self.branches('A\nb\nc\nd\ne\n', 'a\nb\nc\nd\nE\n')
        r = ic.check(self.base, m, c)
        self.assertTrue(r['ok']); self.assertEqual(r['lost'], [])
        self.assertEqual((r['mainOnly'], r['candidateOnly']), (1, 1))
        self.assertEqual([s['state'] for s in r['shared']], ['merged'])

    def test_conflict_fails(self):
        m, c = self.branches('X\nb\nc\nd\ne\n', 'Y\nb\nc\nd\ne\n')
        r = ic.check(self.base, m, c)
        self.assertFalse(r['ok']); self.assertEqual(r['conflicts'], ['shared.txt'])

    def test_identical_shared_change(self):
        m, c = self.branches('Z\nb\nc\nd\ne\n', 'Z\nb\nc\nd\ne\n')
        r = ic.check(self.base, m, c)
        self.assertTrue(r['ok']); self.assertEqual(r['shared'][0]['state'], 'identical')

    def test_base_must_be_ancestor(self):
        m, c = self.branches('A\nb\nc\nd\ne\n', 'a\nb\nc\nd\nE\n')
        self.assertIn('error', ic.check(c, m, c))


if __name__ == '__main__':
    unittest.main()
