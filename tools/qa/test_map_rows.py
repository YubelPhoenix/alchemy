"""field/maps.c names every map by the number of its resource. A resource put in the middle of the directory moves all the numbers after it (29 December 2026:
four battle sprites did, and every house in the Last Quays crashed). Each of our own maps must still be where its row says."""
import re
from pathlib import Path

T = Path(__file__).resolve().parents[2] / 'games/tbs/src'


def test_every_row_names_a_whole_map():
    s = (T / 'system/resource/directory.s').read_text()
    names = re.findall(r'^\tresource (\w+),', s, re.M)
    rows = [[int(v) for v in r.split(',')] for r in re.findall(r'\{\{([\d, ]+)\}\}', (T / 'field/maps.c').read_text())]
    assert len(rows) > 300
    fabricated = [r for r in rows if r[0] >= 1204]
    shift = names.index('Field_FabLastQuays') - 1260
    for r in fabricated:
        first = names[r[0] + shift]
        assert first.startswith('Field_Fab') and '_' not in first[9:], (r, first)
        assert names[r[1] + shift] == first + '_Palette', (r, names[r[1] + shift])
