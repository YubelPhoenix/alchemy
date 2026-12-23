#!/usr/bin/env python3
"""The battle picture for Nereth's open ground: Lost Age's meadow at the hour that world is always in, under
its violet cloud, lit by the moon that never sets. No sun, no daylight blue (docs/nereth-places-and-story.md)."""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
TLA = ROOT / 'games/tla/src/graphics/backdrop'
OUT = ROOT / 'games/tbs/src/graphics/battle_bg/nereth_ground.png'


MOON = 40  # across; its top stays clear of the battle menu
MOON_AT = 110, 35


def moon():
    """Lost Age's great moon as a true circle. Its art stops at the picture's top edge, fifteen rows short
    of the moon's own, so those rows are the ones below them turned over."""
    art = np.asarray(Image.open(TLA / 'purple_moon.png').convert('RGB'))
    middle, centre, radius = 78, 50, 64
    rows = np.abs(np.arange(centre - radius, centre + radius + 1))
    face = art[rows][:, middle - radius:middle + radius + 1].copy()
    yy, xx = np.mgrid[-radius:radius + 1, -radius:radius + 1]
    face[np.hypot(xx, yy) > radius - 2] = (214, 178, 214)  # an even rim all the way round
    return np.asarray(Image.fromarray(face).resize((MOON, MOON), Image.Resampling.LANCZOS)).astype(float)


def picture():
    ground = np.asarray(Image.open(TLA / 'grassland_b.png').convert('RGB')).astype(float)
    sky = np.asarray(Image.open(TLA / 'dusk_clouds.png').convert('RGB')).astype(float)
    red, green, blue = ground[..., 0], ground[..., 1], ground[..., 2]
    # Everything above the hills that is not leaf or bark is sky, the gaps in the leaves too.
    rows = np.arange(120)[:, None]
    is_sky = (rows < 66) & (blue > green + 4) & (blue > 110) | (rows < 58) & (ground.min(2) > 200)
    ground = ground * .5 + ground.mean(2, keepdims=True) * .5
    out = ground * (.48, .42, .70) + (4, 0, 14)
    clouds = sky * (.54, .43, .74) + (0, 0, 8)
    face = moon()
    yy, xx = np.mgrid[:120, :256]
    away = np.hypot(xx + .5 - MOON_AT[0], yy + .5 - MOON_AT[1])
    halo = np.clip(1 - (away - MOON / 2) / 34, 0, 1)[..., None] ** 2
    clouds += halo * (52, 34, 62)
    radius = MOON / 2 - .5
    for y, x in zip(*np.where(away < radius + .5)):
        cover = min(1, radius + .5 - away[y, x]) * .88  # a little cloud over it
        spot = face[y - MOON_AT[1] + MOON // 2, x - MOON_AT[0] + MOON // 2]
        clouds[y, x] = spot * cover + clouds[y, x] * (1 - cover)
    out[is_sky] = clouds[is_sky]
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))


def main():
    im = picture().quantize(128, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    colours = (im.getpalette() + [0] * 384)[:384]
    im.putpalette([v // 8 * 8 for v in colours])
    im.save(OUT)


if __name__ == '__main__':
    main()
