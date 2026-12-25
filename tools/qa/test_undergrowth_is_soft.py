"""What looks walkable is walkable: the shrubs of flora.py look like tufts of grass, so no map may make them solid (25 December 2026: they shut 100 squares of open grass)."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
MAKERS = sorted(p for p in (ROOT / 'tools/ashfall_devkit/map_factory').glob('*.py') if 'flora.dress' in p.read_text() and p.name != 'flora.py')
SOFT = ('shrub', 'grass', 'flowers', 'reeds', 'weed')


@pytest.mark.parametrize('path', MAKERS, ids=lambda p: p.stem)
def test_only_trees_and_stones_stand(path):
    rules = re.findall(r'stands = lambda q: (.*?)(?:;|#|$)', path.read_text(), re.M)
    assert rules, 'the rule for what is solid was not found'
    for rule in rules:
        assert not [w for w in SOFT if w in rule], rule


@pytest.mark.parametrize('folder,squares', [('fab_deepberth', ((52, 35), (54, 36), (55, 34), (45, 8), (51, 4), (40, 15), (41, 15), (36, 34))), ('fab_shoal', ((6, 3), (8, 4), (12, 3), (23, 2), (32, 2), (38, 3)))])
def test_open_ground_is_open(folder, squares):
    rows = [[int(c.split(':')[1], 16) for c in r.split()] for r in (ROOT / 'games/tbs/src/map' / folder / 'map.txt').read_text().split('\n')[1:] if ':' in r]
    assert not [(x, z) for x, z in squares if rows[z][x] == 255]
