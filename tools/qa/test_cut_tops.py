"""What is lifted off the originals' snow to stand in a map of ours comes whole. ("your first image has cut tree tops", the author, 30 December 2026:
the tips of the firs lie on the original map's third layer, which nobody had asked for.) Every lifted piece must end in a point or an edge of its own, not in a ruled line across its top."""
import re
import sys
from pathlib import Path

import numpy as np

FACTORY = Path(__file__).resolve().parents[1] / 'ashfall_devkit/map_factory'


def test_lifted_pieces_are_whole():
    sys.path.insert(0, str(FACTORY))
    from deepberth import art
    from duskwatch import lifted
    seen, flat = 0, []
    for f in FACTORY.glob('*.py'):
        for n, box, layers in re.findall(r'lifted\(art\((\d+), \(([\d., ]+)\)(?:, \(([\d, ]*)\))?\)\)', f.read_text()):
            box = tuple(int(v) for v in box.split(','))
            layers = tuple(int(v) for v in (layers or '0,1').split(',') if v.strip())
            on = lifted(art(int(n), box, layers))[..., 3] > 0
            whole = lifted(art(int(n), box, (0, 1, 2)))[..., 3] > 0
            seen += 1
            rows = np.nonzero(on.any(1))[0]
            if np.nonzero(whole.any(1))[0][0] < rows[0] and on[rows[0]].sum() > 6:
                flat.append((f.name, n, box))
    assert seen and not flat, flat


def test_the_fir_is_a_fir_alone():
    """its tip is a point, and nothing of the hut above it came along"""
    sys.path.insert(0, str(FACTORY))
    from duskwatch import fir_tree
    on = fir_tree()[..., 3] > 0
    top = np.nonzero(on.any(1))[0][0]
    assert on[top].sum() <= 3 and on[top + 1].sum() <= 4 and on[top + 5].sum() <= 24
