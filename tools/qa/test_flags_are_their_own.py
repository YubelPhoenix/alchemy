"""No two of Ashfall's save flags share a number, and none lies in a byte or a row that is kept for something else (25 December 2026: the Shoal-Market's six were the
Forbidden Sanctum's six; caught before the build went out)."""
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEXT = (ROOT / 'games/tbs/include/flags.h').read_text()
FLAGS = [(m[1], int(m[2], 16)) for m in re.finditer(r'^#define (FLAG_\w+)\s+(0x[0-9a-fA-F]+)\b', TEXT, re.M)]
OURS = [(n, v) for n, v in FLAGS if 0xa00 <= v < 0xf00]
# the first flag of a row that is reached by number, and how many it has
ROWS = {'FLAG_ASHFALL_NAVAL_BEACH_DATA0': 8, 'FLAG_ASHFALL_NAVAL_BEACH_DATA1': 8, 'FLAG_ASHFALL_NAVAL_BEACH_DATA2': 8, 'FLAG_BLACKMERE_THEFT_AMOUNT': 8, 'FLAG_LOWER_WORLD_FOUND_FIRST': 8,
        'FLAG_LOWER_WORLD_FOUND_NINTH': 4, 'FLAG_LOWER_WORLD_FOUND_THIRTEENTH': 8, 'FLAG_LOWER_WORLD_SHIP_BEACH_DATA0': 8, 'FLAG_LOWER_WORLD_SHIP_BEACH_DATA1': 8}
INSIDE = {'FLAG_LOWER_WORLD_FOUND_HARBOUR_MERCY'}      # a name for one flag of its own row


def test_no_two_share_a_number():
    by = defaultdict(set)
    for n, v in OURS:
        by[v].add(n)
    assert not {hex(v): sorted(n) for v, n in by.items() if len(n) > 1}


def test_nothing_lies_in_a_row_that_is_reached_by_number():
    at = dict(OURS)
    for row, size in ROWS.items():
        assert row in at, row
        assert not [n for n, v in OURS if at[row] < v < at[row] + size and n not in INSIDE], row
