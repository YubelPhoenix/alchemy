"""Composite.merge_words: two layers on one plane without losing the one behind."""
import sys
from pathlib import Path
from types import SimpleNamespace
import pytest
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2] / 'qa/map_graphics')]
import composite


def source(*tiles, palette):
    """One sheet of 8x8 tiles (index rows), in viewer.tile_pixels' shape."""
    px = [0] * (256 * 128)
    for t, tile in enumerate(tiles):
        for i, v in enumerate(tile):
            px[i // 8 * 256 + t * 8 + i % 8] = v
    blank = (256, [0] * (256 * 128))
    return SimpleNamespace(ref='t', dir='t', d=dict(header=[0] * 7 + [1, 1, 1], art=[(256, px), blank, blank], palette=palette, animationInventory=dict(destinationTiles=[])))


ROOF = tuple(1 if y < 3 else 0 for y in range(8) for x in range(8)); WALL = tuple(2 if x < 6 else 0 for y in range(8) for x in range(8))
PAL = [(0, 0, 0), (200, 0, 0), (0, 200, 0)] + [(0, 0, 0)] * 13 + [(0, 0, 0)] + [(8 * i, 0, 0) for i in range(1, 16)] + [(0, 0, 0)] + [(0, 8 * i, 0) for i in range(1, 16)]


def shown(c, w):
    c.finalize(); e = c.final_word(w); t = c.tiles[e & 1023]; row = c._filled()[e >> 12]
    return [row[v] if v else None for v in (t[(7 - j if e & 2048 else j) * 8 + (7 - i if e & 1024 else i)] for j in range(8) for i in range(8))]


def test_the_wall_shows_wherever_the_roof_does_not():
    c = composite.Composite(); s = source((0,) * 64, ROOF, WALL, palette=PAL); roof, wall = c.translate(s, 0, (1, 2))
    assert shown(c, c.merge_words(roof, wall)) == [PAL[1] if y < 3 else PAL[2] if x < 6 else None for y in range(8) for x in range(8)]


def test_flips_blanks_and_reuse():
    c = composite.Composite(); s = source((0,) * 64, ROOF, WALL, palette=PAL); roof, wall = c.translate(s, 0, (1 | 2048, 2 | 1024))
    m = c.merge_words(roof, wall); assert c.merge_words(roof, wall) == m and c.merge_words(0, wall) == wall and c.merge_words(roof, 0) == roof
    assert shown(c, m) == [PAL[1] if y > 4 else PAL[2] if x > 1 else None for y in range(8) for x in range(8)]


def test_a_merge_past_fifteen_colours_is_an_error():
    many = tuple(i % 15 + 1 if y < 4 else 0 for y in range(8) for i in range(8 * y, 8 * y + 8)); full = tuple(i % 15 + 1 for i in range(64))
    c = composite.Composite(); s = source((0,) * 64, many, full, palette=PAL); a, b = c.translate(s, 0, (1 | 1 << 12, 2 | 2 << 12))
    with pytest.raises(composite.LimitError):
        c.merge_words(a, b)
