"""The Kraken and the Fusion Dragon are drawn in two halves. Their right halves stood in the rows that Ash Jenna and Heart
took over, so for a time one half of each was somebody else (found 29 December 2026)."""
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
MONSTERS = 'games/%s/src/graphics/monster/%s.png'


def test_right_halves_are_their_own():
    for ours, original in (('kraken_right', 'slime'), ('fusion_dragon_right', 'purple_beast')):
        assert Image.open(ROOT / (MONSTERS % ('tbs', ours))).tobytes() == Image.open(ROOT / (MONSTERS % ('tla', original))).tobytes()
    sheets = (ROOT / 'games/tbs/src/system/resource/animdata.s').read_text()
    header = (ROOT / 'games/tbs/include/graphics/resource.h').read_text()
    for name, sheet in (('KRAKEN', 'Kraken'), ('FUSION_DRAGON', 'FusionDragon')):
        right = re.search(r'#define SPRITE_%s_RIGHT (\d+)' % name, header)[1]
        assert f'ResourceId_{sheet}RightSprites, {right}\n' in sheets
        for table in ('sprites', 'spriteja', 'spriteit'):
            rows = (ROOT / f'games/tbs/src/graphics/sprite/{table}.tsv').read_text()
            left = re.search(r'#define SPRITE_%s (\d+)' % name, header)[1]
            size = lambda sprite: re.search(rf'^SPR_{sprite}\t(\d+\t\d+\t\w+)\t20\t(-?32)\t', rows, re.M).groups()
            assert size(left)[0] == size(right)[0] and size(left)[1] == '-32' and size(right)[1] == '32'
