"""Weyard's world map keeps its own pictures. (24 December 2026: Nereth's lands were drawn into tiles that Weyard's mountains use, and blocks of sea showed on
the mountain south of Gondowan Cave.) Nereth draws into tiles_lower_c and tiles_lower_d; the shared ground (a, b) and Weyard's c and d stay as they were."""
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image
ART = Path(__file__).resolve().parents[2] / 'games/tbs/src/graphics/world_map'
KEPT = {
    'a': '9f391a3a10a4b54308287a1feec3465c07c09b713453766537e80dc05c176917',
    'b': '426eef75697b3af259dcdfe03c2be4cf8c25ba1d66a50623505c1ffd4903f9d3',
    'c': '984f8f5d22e8772cc645f09c156b350028584e5ae7c165556821cee6dd533a66',
    'd': '06bb02f86092dc140d72cb2c02cdb5eef4e111158a51f6e2c430fe4dd3b053b9',
}


def test_weyards_tiles_are_as_they_were():
    for s, h in KEPT.items(): assert hashlib.sha256(np.array(Image.open(ART / f'tiles_{s}.png')).tobytes()).hexdigest() == h, f'tiles_{s}.png: draw Nereth in tiles_lower_c and tiles_lower_d'


def test_nereth_loads_its_own():
    s = (ART.parents[1] / 'field/world_map_resources.c').read_text().split('// The lower world')[1]; assert 'TilesLowerC' in s and 'TilesLowerD' in s
