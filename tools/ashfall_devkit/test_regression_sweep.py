from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regression_sweep import classify, shards, ROOT

GOOD = {'exit': 0, 'timeout': False}


@pytest.mark.parametrize('body,count,run,status', [
    ('<testcase/>', 1, GOOD, 'pass'),
    ('<testcase/>', 2, GOOD, 'unverified'),
    ('<testcase><skipped/></testcase>', 1, GOOD, 'unverified'),
    ('<testcase><failure/></testcase>', 1, {'exit': 1, 'timeout': False}, 'failed'),
    ('<testcase><error/></testcase>', 1, GOOD, 'failed'),
    ('<testcase/>', 1, {'exit': -15, 'timeout': True}, 'unverified'),
    ('<testcase/>', 1, {'exit': 2, 'timeout': False}, 'unverified'),
])
def test_receipt_classification(tmp_path, body, count, run, status):
    xml = tmp_path / 'result.xml'
    xml.write_text('<testsuites><testsuite>'+body+'</testsuite></testsuites>')
    assert classify(count, GOOD, run, xml)['status'] == status


def test_missing_or_broken_receipt(tmp_path):
    xml = tmp_path / 'result.xml'
    assert classify(3, GOOD, GOOD, xml)['status'] == 'unverified'
    xml.write_text('<broken>')
    assert classify(3, GOOD, GOOD, xml)['status'] == 'unverified'
    assert classify(0, {'exit': 2, 'timeout': False}, None, xml)['status'] == 'unverified'


def test_shards_cover_all_sdk_and_collision_tests():
    groups = shards(ROOT)
    paths = []
    for members in groups.values():
        for member in members:
            p = ROOT / member
            paths.extend(p.rglob('test_*.py') if p.is_dir() else [p])
    expected = list((ROOT / 'tools/ashfall_devkit').rglob('test_*.py')) + list((ROOT / 'tools/qa/collision/tests').rglob('test_*.py'))
    assert len(paths) == len(set(paths))
    assert set(paths) == set(expected)


def test_junit_requires_exact_collected_test_identities(tmp_path):
    xml = tmp_path / 'result.xml'
    ids = ['tools/test_one.py::Suite::test_a', 'tools/test_one.py::test_b[a::b]']
    xml.write_text('<testsuites><testsuite><testcase classname="tools.test_one.Suite" name="test_a"/><testcase classname="tools.test_one" name="test_b[a::b]"/></testsuite></testsuites>')
    assert classify(2, GOOD, GOOD, xml, ids)['status'] == 'pass'
    xml.write_text('<testsuites><testsuite><testcase classname="tools.test_one.Suite" name="test_a"/><testcase classname="tools.test_one.Suite" name="test_a"/></testsuite></testsuites>')
    result = classify(2, GOOD, GOOD, xml, ids)
    assert result['status'] == 'unverified' and result['reason'] == 'JUnit identity mismatch'


def test_junit_same_count_different_test_is_unverified(tmp_path):
    xml = tmp_path / 'result.xml'
    xml.write_text('<testsuites><testsuite><testcase classname="tools.test_one" name="test_wrong"/></testsuite></testsuites>')
    assert classify(1, GOOD, GOOD, xml, ['tools/test_one.py::test_expected'])['status'] == 'unverified'


def test_fixture_identity_refuses_nonroot_dirty_and_missing_resources(tmp_path):
    from regression_sweep import fixture_identity
    import subprocess
    def git(*args):
        subprocess.run(['git', '-C', str(tmp_path), *args], check=True, capture_output=True)
    git('init', '-q')
    git('config', 'user.name', 'Test')
    git('config', 'user.email', 'test@example.invalid')
    git('commit', '--allow-empty', '-qm', 'empty')
    with pytest.raises(ValueError, match='missing'):
        fixture_identity(tmp_path)
    for rel in ('games/tbs/src/field/scenes.s', 'tools/ashfall_qa/flag_registry.py'):
        f = tmp_path / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text('fixture')
    with pytest.raises(ValueError, match='clean'):
        fixture_identity(tmp_path)
    git('add', '.'); git('commit', '-qm', 'fixture')
    a = fixture_identity(tmp_path)
    assert a['path'] == str(tmp_path) and len(a['head']) == 40 and len(a['tree']) == 40
    with pytest.raises(ValueError, match='root'):
        fixture_identity(tmp_path / 'games')
    (tmp_path / 'games/tbs/src/field/scenes.s').write_text('modified')
    with pytest.raises(ValueError, match='clean'):
        fixture_identity(tmp_path)


def test_active_baseline_requires_exact_clean_checkpoint(tmp_path):
    from regression_sweep import baseline_identity
    import subprocess

    def git(*args):
        return subprocess.check_output(['git', '-C', str(tmp_path), *args], text=True).strip()

    git('init', '-q')
    git('config', 'user.name', 'Test')
    git('config', 'user.email', 'test@example.invalid')
    game = tmp_path / 'games' / 'source.c'
    game.parent.mkdir()
    game.write_text('fixture')
    git('add', '.')
    git('commit', '-qm', 'game')
    first = git('rev-parse', 'HEAD')
    git('commit', '--allow-empty', '-qm', 'tools')
    head = git('rev-parse', 'HEAD')
    with pytest.raises(ValueError, match='baseline gameplay tree unavailable'):
        baseline_identity(tmp_path)
    with pytest.raises(ValueError, match='full lowercase'):
        baseline_identity(tmp_path, head[:8])
    with pytest.raises(ValueError, match='match HEAD exactly'):
        baseline_identity(tmp_path, first)
    checked = baseline_identity(tmp_path, head)
    assert checked['head'] == checked['baseline'] == head
    assert checked['games'] == checked['frozen_games']
    game.write_text('dirty')
    with pytest.raises(ValueError, match='clean checkout'):
        baseline_identity(tmp_path, head)
