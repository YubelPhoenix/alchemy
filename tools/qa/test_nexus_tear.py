"""The Nexus's torn floors (map_factory/nexus_tear.py): only pictures changed, and the pieces that wait beside the map kept their places."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / 'games/tbs/src/map/fab_rift_nexus'


def test_the_grid_keeps_its_empty_rows_and_every_picture_exists():
    """dropping them once put the shimmer's pictures out of reach, and a hole in the floor"""
    rows = (D / 'map.txt').read_text().split('\n')[1:]; n = len((D / 'metatiles.tsv').read_text().splitlines()) - 1
    assert len(rows) >= 108 and sum(not r for r in rows[84:104]) >= 16
    assert all(int(c.split(':')[0], 16) & 4095 < n for r in rows for c in r.split())
    for z in range(104, 108): assert all(int(c.split(':')[0], 16) & 4095 for c in rows[z].split()[80:96])


def test_its_new_sheet_and_colours_are_its_own():
    s = (D / 'map.s').read_text(); assert 'tiles_b.4bpp.mtf' in s and 'palette.gbapal.lz' in s and (D / 'tiles_b.png').is_file() and (D / 'palette.png').is_file()
    used = {int(v, 16) & 1023 for l in (D / 'metatiles.tsv').read_text().splitlines()[1:] for v in l.split('\t')}; assert max(used) < 1024 and any(u >= 512 for u in used)


def test_walls_and_heights_are_the_puzzle_s():
    g = [[c.split(':') for c in r.split()] for r in (D / 'map.txt').read_text().split('\n')[1:]]; kind = lambda x, z: int(g[z][x][1], 16)
    assert kind(20, 5) == 0x25 and [kind(x, 41) for x in (19, 20, 21)] == [1, 1, 1] and all(kind(x, 24) == 0 for x in range(16, 24)) and all(kind(x, 15) == 255 for x in range(18, 22))
