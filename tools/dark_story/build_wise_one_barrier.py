#!/usr/bin/env python3
"""Native 64x64 indexed body layer; no edits to the five directional body views."""
from pathlib import Path
import math
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'games/tbs/src/graphics/sprite'
DEST = ART / 'spr_514.png'


def build():
    palette = Image.open(ART / 'spr_252.png').getpalette()
    # Subdued cyan rim, bright white-blue on contact; shared OBJ palette.
    dim, mid, light, white = 86, 129, 165, 215
    cells = []
    for i in range(13):
        cell = Image.new('P', (64, 64))
        cell.putpalette(palette)
        d = ImageDraw.Draw(cell)
        if i != 12:
            if i < 3:
                d.ellipse((4, 0, 59, 54), outline=dim)
                d.arc((4, 0, 59, 54), 205 + i * 18, 290 + i * 18, fill=mid)
                d.arc((5, 1, 58, 53), 28 + i * 16, 68 + i * 16, fill=mid)
            elif i < 9:
                phase = (i - 3) % 3
                d.ellipse((4, 0, 59, 54), outline=(light, mid, dim)[phase])
                d.arc((2, 0, 61, 56), 155, 250, fill=(white, light, mid)[phase], width=1)
                d.arc((2, 0, 61, 56), 290, 385, fill=(white, light, mid)[phase], width=1)
                if i >= 6:
                    d.ellipse((7 + phase * 3, 3 + phase * 3, 56 - phase * 3, 51 - phase * 3), outline=(light, mid, dim)[phase])
            else:
                # Meteor: open the shell from the top, then fragment outwards.
                age = i - 9
                for start in (12, 72, 132, 192, 252, 312):
                    end = start + 47 - age * 12
                    d.arc((1, 0, 62, 57 + age * 2), start, end, fill=(white, light, mid)[age], width=2 if age == 0 else 1)
                for angle in range(0, 360, 45):
                    rad = math.radians(angle + 13)
                    x = round(31.5 + (24 + age * 5) * math.cos(rad))
                    y = round(27 + (22 + age * 5) * math.sin(rad))
                    if 0 <= x < 64 and 0 <= y < 64:
                        d.point((x, y), fill=(white, light, mid)[age])
        cells.append(cell)
    sheet = Image.new('P', (64, 64 * len(cells)))
    sheet.putpalette(palette)
    for i, cell in enumerate(cells):
        sheet.paste(cell, (0, 64 * i))
    return sheet


if __name__ == '__main__':
    result = build()
    if '--check' in sys.argv:
        old = Image.open(DEST)
        sys.exit(0 if old.size == result.size and old.tobytes() == result.tobytes() else 'stale barrier art')
    result.save(DEST)
