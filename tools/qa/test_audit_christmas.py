"""What the author found by watching a film for a minute, and what the audit after it found (25 December 2026)."""
import re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
MAPS = ROOT/'games/tbs/src/map'
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/watch'), str(ROOT/'tools/ashfall_devkit/map_factory'), str(ROOT/'tools/qa/collision')]


def test_still_water_moves():
    import ripple
    for folder in ripple.WATER:
        t = (MAPS/folder/'tileset_anims.tsv').read_text(); assert t.count('frame') >= 8, folder
        assert f'src/map/{folder}/tileset_anims' in (MAPS/folder/'map.s').read_text(), folder


def test_dungeons_below_do_not_play_a_town():
    t = (ROOT/'games/tbs/src/field/ashfall_worlds.c').read_text().split('int AshfallWorlds_Music(')[1].split('\n}')[0]
    line = next(l for l in t.split('\n') if 'SceneId_SaltVein' in l)
    assert 'NorthroadDunrathCitadelF1, NorthroadSepulcherF2' in line and 'Lockworks, RiftScarTrench' in line and 'MUS_NERETH_SEALS' in line
    assert t.index('MournhollowEastHome') < t.index('NorthroadPortVeylan')


def test_nobody_walks_through_a_wall_into_the_dark():
    import offmap
    for n in ('NorthroadEldermereIn01', 'NorthroadEldermereIn02', 'NorthroadEldermereIn03', 'NorthroadEldermereIn04', 'NorthroadEldermereIn05', 'NorthroadEldermereIn06', 'BleakwatchRooms', 'LastQuaysRooms', 'LowerRooms'):
        k, b = offmap.out(n); assert len(b) <= offmap.MOST, (n, b)
