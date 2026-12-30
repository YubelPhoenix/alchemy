"""A boss with company, or who calls for it, may leave any number beaten, and the battle's result is that number. Whoever settles
such a fight must take any win: asking for exactly 1 left Rusk, Saltmaw, the Lamp Moth and the Cistern Beast unbeaten for good (29 December 2026)."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; SCENES = ROOT/'games/tbs/src/scene'
FIGHTS = {'gaol_captain.inc': 1, 'aqueduct.inc': 1, 'quest_sepulcher.inc': 1, 'trench.inc': 1, 'salt_vein.inc': 1, 'lockworks.inc': 1, 'threshold.inc': 1, 'undertow.inc': 1}

def test_any_number_beaten_is_a_win():
    for name in FIGHTS:
        text = (SCENES/name).read_text()
        assert 'sequenceResult' in text, name
        assert not re.search(r'sequenceResult\s*[=!]=\s*[1-9]', text), f'{name} asks for an exact number of beaten foes'
