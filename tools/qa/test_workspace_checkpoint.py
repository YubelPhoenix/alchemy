#!/usr/bin/env python3
"""workspace_checkpoint on scratch repositories: checkpoint with uncommitted edits, additions and deletions,
push, lose the workspace, restore in a fresh clone, verify. python3 tools/qa/test_workspace_checkpoint.py"""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace_checkpoint as wc  # noqa: E402


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


class Checkpoint(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp()); self.remote = self.t / 'remote.git'; self.ws = self.t / 'ws'
        sh(self.t, 'git', 'init', '-q', '--bare', str(self.remote))
        sh(self.t, 'git', 'clone', '-q', str(self.remote), str(self.ws))
        for k, v in (('user.name', 't'), ('user.email', 't@t')):
            sh(self.ws, 'git', 'config', k, v)
        (self.ws / '.gitignore').write_text('out/\n')
        (self.ws / 'a.txt').write_text('one\n'); (self.ws / 'b.txt').write_text('two\n')
        (self.ws / 'big').mkdir(); (self.ws / 'big' / 'asset.bin').write_bytes(bytes(range(256)) * 4096)
        sh(self.ws, 'git', 'add', '.'); sh(self.ws, 'git', 'commit', '-qm', 'base'); sh(self.ws, 'git', 'checkout', '-qb', 'dev/work')
        sh(self.ws, 'git', 'push', '-q', '-u', 'origin', 'dev/work')

    def tearDown(self):
        shutil.rmtree(self.t)

    def dirty(self):
        (self.ws / 'a.txt').write_text('one, edited\n')                 # modified
        (self.ws / 'b.txt').unlink()                                       # deleted
        (self.ws / 'new').mkdir(); (self.ws / 'new' / 'c.txt').write_text('three\n')   # new
        (self.ws / 'game.gba').write_bytes(b'ROM'); (self.ws / 'qa.sav').write_bytes(b'SAVE')  # never captured
        (self.ws / 'out').mkdir(); (self.ws / 'out' / 'build.o').write_bytes(b'x')        # ignored

    def test_checkpoint_leaves_the_workspace_untouched(self):
        self.dirty(); before = sh(self.ws, 'git', 'status', '--porcelain'); idx = (self.ws / '.git' / 'index').read_bytes()
        r = wc.create('next: test', root=self.ws)
        self.assertEqual(r['status'], 'created')
        self.assertEqual(sh(self.ws, 'git', 'status', '--porcelain'), before)
        self.assertEqual((self.ws / '.git' / 'index').read_bytes(), idx)
        self.assertEqual({s['path'] for s in r['skipped']}, {'game.gba', 'qa.sav'})

    def test_reset_and_restore_in_a_fresh_clone(self):
        self.dirty(); r = wc.create('next: restore it', push=True, root=self.ws)
        self.assertEqual(r['pushed'], 'origin/checkpoint/dev/work')
        fresh = self.t / 'fresh'; sh(self.t, 'git', 'clone', '-q', str(self.remote), str(fresh))
        out = wc.restore('checkpoint/dev/work', fetch=True, root=fresh)
        self.assertEqual(out['status'], 'restored'); self.assertEqual(out['verify']['status'], 'matches', out['verify'])
        self.assertEqual((fresh / 'a.txt').read_text(), 'one, edited\n')
        self.assertFalse((fresh / 'b.txt').exists()); self.assertEqual((fresh / 'new' / 'c.txt').read_text(), 'three\n')
        self.assertFalse((fresh / 'game.gba').exists()); self.assertFalse((fresh / '.ashfall-checkpoint').exists())
        self.assertEqual(sh(fresh, 'git', 'rev-parse', '--abbrev-ref', 'HEAD'), 'dev/work')
        self.assertEqual(out['note'], 'next: restore it')

    def test_second_checkpoint_chains_and_shares_unchanged_objects(self):
        self.dirty(); first = wc.create(root=self.ws, push=True)['commit']
        (self.ws / 'a.txt').write_text('one, edited again\n'); second = wc.create(root=self.ws, push=True)['commit']
        self.assertIn(first, sh(self.ws, 'git', 'rev-list', '--parents', '-n', '1', second))
        # the large asset is the same blob in both: content addressing means it is never packaged twice
        self.assertEqual(sh(self.ws, 'git', 'rev-parse', f'{first}:big/asset.bin'), sh(self.ws, 'git', 'rev-parse', f'{second}:big/asset.bin'))

    def test_restore_refuses_a_dirty_tree_and_verify_reports_drift(self):
        self.dirty(); wc.create(root=self.ws)
        with self.assertRaises(wc.CheckpointError):
            wc.restore(root=self.ws)
        (self.ws / 'new' / 'c.txt').write_text('drifted\n')
        self.assertEqual(wc.verify(root=self.ws)['status'], 'differs')


if __name__ == '__main__':
    unittest.main(verbosity=1)
