"""Guard checks for the detached editor integration contract."""
from pathlib import Path
import pytest
from editor_bridge import private_files, review


def test_private_resources(tmp_path):
    folder = tmp_path / 'map'; folder.mkdir()
    a = folder / 'a.png'; b = folder / 'b.png'
    a.write_bytes(b'a'); b.write_bytes(b'b')
    assert private_files(tmp_path, [a, b], folder) == [a, b]


def test_reject_alias(tmp_path):
    folder = tmp_path / 'map'; folder.mkdir()
    a = folder / 'a.png'; a.write_bytes(b'a')
    b = folder / 'b.png'; b.symlink_to(a)
    with pytest.raises(ValueError, match='aliased'):
        private_files(tmp_path, [a,b], folder)


def test_reject_shared_resource(tmp_path):
    folder = tmp_path / 'map'; folder.mkdir()
    a = tmp_path / 'shared.png'; a.write_bytes(b'a')
    with pytest.raises(ValueError, match='not private'):
        private_files(tmp_path, [a], folder)


def test_reject_missing_resource(tmp_path):
    with pytest.raises(ValueError):
        private_files(tmp_path, [None], tmp_path)


def test_reject_existing_output(tmp_path):
    with pytest.raises(ValueError, match='output must be new'):
        review(tmp_path/'none', tmp_path, tmp_path, tmp_path/'compiler')


def test_reject_noncomposite(tmp_path):
    p = tmp_path / 'spec.json'; p.write_text('{"composite": false}')
    with pytest.raises(ValueError, match='composite'):
        review(p, tmp_path/'editor', tmp_path/'out', tmp_path/'compiler')
    assert not (tmp_path/'out').exists()


def test_reject_unsafe_map_identifier(tmp_path):
    p = tmp_path / 'spec.json'; p.write_text('{"composite": true, "id":"../unsafe", "label":"A"}')
    with pytest.raises(ValueError, match='identifier'):
        review(p, tmp_path/'editor', tmp_path/'out', tmp_path/'compiler')
    assert not (tmp_path/'out').exists()


def test_reject_locked_regeneration(tmp_path):
    p = tmp_path / 'spec.json'; p.write_text('{"composite": true, "id":"test", "label":"Test", "locked":[[0,0,1,1]]}')
    with pytest.raises(ValueError, match='unlocked'):
        review(p, tmp_path/'editor', tmp_path/'out', tmp_path/'compiler')
    assert not (tmp_path/'out').exists()
