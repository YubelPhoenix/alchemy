"""Run a round guard against the tree of the round that wrote it.

A round guard proves that one round changed only what it meant to (a map, a scene, some messages) by comparing
files with a pinned base. Read against the current tree, later reviewed rounds that touch the same files turn it
red even though that round's scope was right. `@anchored(commit)` runs the guard, unchanged, in a temporary
checkout of `commit` (the round's own commit, where the guard was last edited), so it still fails if that round's
scope was ever wrong, and later rounds are checked by their own guards. Needs full history (CI uses
fetch-depth: 0). Checkouts are temporary and removed at exit.
"""
import atexit
import functools
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_ENV = 'ASHFALL_ROUND_ANCHOR'
_trees = {}


def _tree(commit):
    if commit not in _trees:
        d = tempfile.mkdtemp(prefix=f'round-anchor-{commit}-')
        subprocess.run(['git', 'worktree', 'add', '-q', '--detach', d, commit], cwd=ROOT, check=True,
                       capture_output=True)
        atexit.register(subprocess.run, ['git', 'worktree', 'remove', '--force', d], cwd=ROOT, capture_output=True)
        _trees[commit] = Path(d)
    return _trees[commit]


def _same_guard(test, commit):
    """The guard must be the one its round wrote: the file, without this module's lines, as it was at `commit`.
    An edited guard needs a new anchor (the commit that edits it)."""
    strip = lambda text: [l for l in text.splitlines()
                          if l != 'from round_anchor import anchored' and not l.lstrip().startswith('@anchored(')]
    then = subprocess.run(['git', 'show', f'{commit}:{test.as_posix()}'], cwd=ROOT, check=True,
                          capture_output=True, text=True).stdout
    assert strip((ROOT / test).read_text()) == strip(then), \
        f'{test} was edited after {commit}: anchor it to the commit that edits it'


def anchored(commit):
    """Decorate a round guard with the commit of its own round."""
    def wrap(fn):
        @functools.wraps(fn)
        def run(*args, **kwargs):
            if os.environ.get(_ENV) == commit:       # already inside the round's tree
                return fn(*args, **kwargs)
            test = Path(sys.modules[fn.__module__].__file__).resolve().relative_to(ROOT)
            _same_guard(test, commit)
            node = f'{test.as_posix()}::' + fn.__qualname__.replace('.', '::')
            r = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '-p', 'no:warnings',
                                node], cwd=_tree(commit), env={**os.environ, _ENV: commit},
                               capture_output=True, text=True)
            assert r.returncode == 0, f'{node} fails at its own round {commit}:\n{r.stdout[-4000:]}{r.stderr[-1000:]}'
        return run
    return wrap
