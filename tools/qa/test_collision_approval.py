"""Every approved area still keeps the rule: if it looks walkable, it is walkable."""
import json, sys
from pathlib import Path
import pytest
HERE = Path(__file__).resolve().parent/'collision'; sys.path.insert(0, str(HERE))
import approve
BOOK = json.loads((HERE/'approved.json').read_text())
@pytest.mark.parametrize('scene', sorted(BOOK))
def test_ground_is_honest(scene):
    left, stale = approve.check(scene, BOOK); assert not left, ('map changed since review; look again' if stale else 'looks walkable but is not', left)
