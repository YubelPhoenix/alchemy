"""The installer's all-or-nothing promise, with a failure at every stage, on throwaway copies of the files it touches."""
import json
from pathlib import Path

import pytest

import integrate


@pytest.fixture
def tree(tmp_path, monkeypatch):
    (tmp_path / 'old.c').write_bytes(b'one\n'); (tmp_path / 'same.c').write_bytes(b'x\n')

    class Stage:
        binary = {'fab/new.png': b'\x89png'}

        def changed(self):
            return {'old.c': 'two\n', 'fab/map.txt': 'map\n', 'fab/z.tsv': 'z\n'}
    monkeypatch.setattr(integrate, 'ROOT', tmp_path)
    monkeypatch.setattr(integrate, 'build_stage', lambda p: (dict(id='t', maps=[]), Stage(), {}))
    monkeypatch.setattr(integrate, 'validate_tree', lambda plan, rows: {})
    return tmp_path


def files(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*') if p.is_file() and 'out/' not in str(p)}


@pytest.mark.parametrize('fail_at', range(1, 5))
def test_a_failed_write_changes_nothing(tree, monkeypatch, fail_at):
    before, real, n = files(tree), integrate.os.replace, [0]

    def replace(a, b):
        n[0] += 1
        if n[0] == fail_at:
            raise OSError('disk full')
        return real(a, b)
    monkeypatch.setattr(integrate.os, 'replace', replace)
    assert integrate.apply(tree / 'plan.json')['rolled_back'] and files(tree) == before


@pytest.mark.parametrize('error', (ValueError, SystemExit, KeyboardInterrupt))
def test_a_failed_validation_changes_nothing(tree, monkeypatch, error):
    before = files(tree)

    def bad(plan, rows):
        raise error('stop')
    monkeypatch.setattr(integrate, 'validate_tree', bad)
    if error is KeyboardInterrupt:
        with pytest.raises(KeyboardInterrupt):
            integrate.apply(tree / 'plan.json')
    else:
        assert integrate.apply(tree / 'plan.json')['status'] == 'failed'
    assert files(tree) == before


def test_journal_precedes_the_first_write_and_undoes_a_killed_run(tree, monkeypatch):
    before, real = files(tree), integrate.os.replace

    def killed(a, b):
        journal, = (tree / 'out/mapfab_journal').glob('*.json')        # already complete
        assert set(json.loads(journal.read_text())['after']) == {'old.c', 'fab/map.txt', 'fab/z.tsv', 'fab/new.png'}
        real(a, b)
    monkeypatch.setattr(integrate.os, 'replace', killed)
    journal = Path(integrate.apply(tree / 'plan.json')['journal'])
    (tree / 'fab/z.tsv').unlink(); (tree / 'old.c').write_bytes(b'one\n')   # as if the run had died half way
    assert integrate.rollback(journal)['status'] == 'rolled_back' and files(tree) == before


def test_rollback_refuses_a_later_edit(tree):
    journal = integrate.apply(tree / 'plan.json')['journal']; (tree / 'old.c').write_bytes(b'mine\n')
    assert integrate.rollback(journal) == dict(status='refused', reason='files changed since apply; restore by hand or pass --force', edited=['old.c'])
