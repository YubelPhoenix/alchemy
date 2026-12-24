"""Nereth's water moves without a jump, and each stretch the way its channel runs. (24 December 2026: the sea's script left out eight of its 32 pictures.)"""
import re
from pathlib import Path
import numpy as np
from PIL import Image
MAPS = Path(__file__).resolve().parents[2] / 'games/tbs/src/map'


def channels(script):
    out = {}
    for l in script.read_text().split('\n'):
        q = l.split('\t')
        if q[0] == 'frame' and q[2] == '8': out.setdefault(int(q[3], 0), []).append(int(q[1], 0) - 0x600)
    return out


def glides(place, frames, dx, dz):
    a = np.array(Image.open(place / 'tiles_d.png')); tile = lambda s: a[s // 32 * 8:s // 32 * 8 + 8, s % 32 * 8:s % 32 * 8 + 8]
    p = [np.block([[tile(s + z * 2 + x) for x in range(2)] for z in range(4)]) for s in frames]
    return all(np.array_equal(np.roll(q, (dz, dx), (0, 1)), n) for q, n in zip(p, p[1:] + p[:1]))      # the last leads back to the first


def test_the_sea_never_jumps():
    places = [m.parent for m in MAPS.glob('fab_*/map.s') if 'fab_port_veylan/tileset_anims' in m.read_text()]; assert len(places) >= 8
    frames = channels(MAPS / 'fab_port_veylan/tileset_anims.tsv')[0x5e0]
    for p in places: assert glides(p, frames, 0, 1), p.name


def test_the_last_quays_streams_run_with_their_beds():
    p = MAPS / 'fab_last_quays'; c = channels(p / 'tileset_anims.tsv')
    assert glides(p, c[0x5e0], 0, 1) and glides(p, c[0x5d8], -2, 2)
