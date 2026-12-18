#!/usr/bin/env python3
"""The playable prologue's battle backdrop: the Vale storm's picture under burning colours. Only the palette changes."""
import sys
from pathlib import Path
from PIL import Image

BG = Path(__file__).resolve().parents[2] / 'games/tbs/src/graphics/battle_bg'


def build():
    image = Image.open(BG / 'vale_storm.png').copy()
    source = image.getpalette()
    out = []
    for i in range(len(source) // 3):
        r, g, b = source[3 * i:3 * i + 3]
        grey = (2 * r + 4 * g + b) / 7
        if r > 150 and r > g + 12 and b < 120:          # thatch and timber in the light: alight
            colour = (min(248, grey * .7 + 95), grey * .45 + 18, 16)
        elif b > g + 8 and b > r:                       # sky, rain and blue shade: a red haze
            colour = (grey * .62 + 34, grey * .25 + 6, grey * .2 + 8)
        else:                                           # grass, leaves and stone: ash
            colour = (grey * .46 + 14, grey * .38 + 8, grey * .36 + 10)
        out += [int(min(248, max(0, c))) & 0xf8 for c in colour]
    image.putpalette(out)
    return image


if __name__ == '__main__':
    image = build()
    if '--check' in sys.argv:
        old = Image.open(BG / 'another_vale.png')
        sys.exit(0 if old.tobytes() == image.tobytes() and old.getpalette() == image.getpalette() else 'another_vale.png is stale')
    image.save(BG / 'another_vale.png')
