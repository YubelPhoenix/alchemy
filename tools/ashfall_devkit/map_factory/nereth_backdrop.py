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


def deck():
    """The ship's deck on Nereth's sea: Lost Age's deck by that moon, a lamp lit in the cabin."""
    ground = np.asarray(Image.open(TLA / 'ship_deck.png').convert('RGB')).astype(float)
    sky = np.asarray(Image.open(TLA / 'dusk_clouds.png').convert('RGB')).astype(float)
    red, green, blue = ground[..., 0], ground[..., 1], ground[..., 2]
    rows, cols = np.mgrid[:120, :256]
    open_air = (blue > red + 22) & (blue > 150) | (ground.min(2) > 205) & (abs(blue - red) < 26)
    seen, todo = np.zeros((120, 256), bool), [(0, x) for x in range(256) if open_air[0, x]]
    while todo:
        y, x = todo.pop()
        if 0 <= y < 78 and 0 <= x < 256 and open_air[y, x] and not seen[y, x]:
            seen[y, x] = True
            todo += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    seen |= (rows < 72) & (blue > red + 40) & (blue > 170)      # the gaps between the ropes
    grey = ground.mean(2, keepdims=True)
    out = (ground * .55 + grey * .45) * (.46, .42, .66) + (4, 0, 14)
    # The cabin's four windows, and what they throw on the planks.
    panes = (rows > 44) & (rows < 61) & (cols > 30) & (cols < 71) & (grey[..., 0] < 95)
    warm = np.clip(1 - np.hypot((cols - 50) / 62, (rows - 84) / 34), 0, 1)[..., None] ** 1.5
    out += warm * (70, 42, 4) * (grey / 160)
    out[panes] = (255, 208, 104)
    clouds = sky * (.54, .43, .74) + (0, 0, 8)
    centre, face = (182, 33), moon()
    away = np.hypot(cols + .5 - centre[0], rows + .5 - centre[1])
    clouds += np.clip(1 - (away - MOON / 2) / 34, 0, 1)[..., None] ** 2 * (52, 34, 62)
    radius = MOON / 2 - .5
    for y, x in zip(*np.where(away < radius + .5)):
        cover = min(1, radius + .5 - away[y, x]) * .88
        clouds[y, x] = face[y - centre[1] + MOON // 2, x - centre[0] + MOON // 2] * cover + clouds[y, x] * (1 - cover)
    # The sea lies along the bottom of the sky, with the moon's road on it.
    water = rows >= 60
    ripple = 10 * np.sin(rows * 2.1 + cols * .35) + 26 * np.clip(1 - abs(cols - centre[0]) / 26, 0, 1) * (np.sin(rows * 2.4 + cols * .9) > 0)
    sea = np.stack([70 + ripple, 34 + ripple, 132 + ripple], -1)
    clouds[water] = sea[water]
    out[seen] = clouds[seen]
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))


def view(h=112):
    """Nereth from the foot of the Endless Stair: the moon that never sets, the sea with its road of light, and
    Varethia's hills on the far side."""
    sky = np.asarray(Image.open(TLA / 'dusk_clouds.png').convert('RGB')).astype(float)
    rows, cols = np.mgrid[:h, :256]
    out = np.resize(sky, (h, 256, 3))[:h] * (.54, .43, .74) + (0, 0, 8)
    centre, face, shore = (150, 52), moon(), 85
    away = np.hypot(cols + .5 - centre[0], rows + .5 - centre[1])
    out += np.clip(1 - (away - MOON / 2) / 34, 0, 1)[..., None] ** 2 * (52, 34, 62)
    radius = MOON / 2 - .5
    for y, x in zip(*np.where(away < radius + .5)):
        cover = min(1, radius + .5 - away[y, x]) * .88
        out[y, x] = face[y - centre[1] + MOON // 2, x - centre[0] + MOON // 2] * cover + out[y, x] * (1 - cover)
    hills = shore - 5 - 5 * np.sin(cols / 23.0 + 1) - 3 * np.sin(cols / 9.0) * (cols % 97 > 30)
    out[(rows > hills) & (rows < shore)] = (38, 26, 66)
    # the sea is the Lost Age's own water in Nereth's violet; the moon lies on it only where a wave stands up to catch it
    import deepberth as D
    a = D.art(91, (4, 0, 8, 4), (2,))[..., :3].astype(float) @ (.3, .59, .11); a = (a - a.min()) / max(1, np.ptp(a)); wave = np.tile(a, (h // a.shape[0] + 2, 256 // a.shape[1] + 1))[:h, :256]
    deep = np.clip((rows - shore) / max(1, h - shore), 0, 1); sea = np.stack([44 + 18 * deep + 30 * wave, 26 + 8 * deep + 20 * wave, 96 + 10 * deep + 40 * wave], -1)
    n = np.random.default_rng(7); drift = np.cumsum(n.normal(0, .8, h)); drift -= np.linspace(drift[0], drift[-1], h); half = 11 + 17 * deep + 2.5 * np.sin(rows * .9)
    near = np.clip(1 - np.abs(cols - centre[0] - drift[:, None]) / half, 0, 1); lit = near * (.35 + wave) * (1 - .35 * deep)
    sea += np.clip(lit * 1.75 - .22, 0, 1)[..., None] * (128, 108, 116)
    out[rows >= shore] = sea[rows >= shore]
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))


def shore():
    """The sand at the Silent Threshold: the Lost Age's rocky beach at low tide, with the moon out over the stones."""
    art = np.asarray(Image.open(TLA / 'rocky_beach.png').convert('RGB')).astype(float)
    h, w = art.shape[:2]
    rows, cols = np.mgrid[:h, :w]
    grey = (art * (.3, .59, .11)).sum(-1, keepdims=True)
    r, g, b = art[..., 0], art[..., 1], art[..., 2]
    first = lambda m: np.where(m.any(0), m.argmax(0), h)
    blue = (b > r + 24) & (b > g)
    out = grey * (.44, .40, .58) + (6, 2, 16)                       # rock and sand by moonlight
    sand = (r > b + 24) & (rows > 60)
    out[sand] = (grey * (.50, .44, .56) + (4, 0, 10))[sand]
    water = (rows >= 46) & ((b > r + 14) | ((b >= r - 4) & (grey[..., 0] > 200)))
    out[water] = (grey * (.50, .30, .86) + (-14, -16, 10))[water]
    sky = np.resize(np.asarray(Image.open(TLA / 'dusk_clouds.png').convert('RGB')).astype(float), (h, 256, 3))[:, :w]
    clouds = sky * (.54, .43, .74) + (0, 0, 8)
    centre, face, radius = (112, 25), moon(), MOON / 2 - .5
    away = np.hypot(cols + .5 - centre[0], rows + .5 - centre[1])
    clouds += np.clip(1 - (away - MOON / 2) / 34, 0, 1)[..., None] ** 2 * (52, 34, 62)
    for y, x in zip(*np.where(away < radius + .5)):
        cover = min(1, radius + .5 - away[y, x]) * .88
        clouds[y, x] = face[y - centre[1] + MOON // 2, x - centre[0] + MOON // 2] * cover + clouds[y, x] * (1 - cover)
    seen = rows < 46
    out[seen] = clouds[seen]
    # The moon on the water: a soft glow that widens toward the sand and lights the sea's own ripples; no strokes of ours.
    reach = 7 + (rows - 46) * .62
    glow = np.exp(-((cols - centre[0]) / reach) ** 2)[..., None]
    own = np.clip((grey - 118) / 46, 0, 1)                          # where the beach's own artist put light on a wave
    lit = out + glow * (30, 23, 26) + glow * own * (58, 46, 40)
    out[water] = lit[water]
    near = np.clip(1 - np.abs(rows - 46) / 3, 0, 1)[..., None]      # and the far edge fades into the sky
    out[water] = (out * (1 - near * .45) + np.array((70, 40, 118)) * near * .45)[water]
    return Image.fromarray(np.clip(out, 0, 255).astype('uint8'))


def sea_cave():
    """The cave the tide runs through: the Lost Age's blue cave, green with weed and nearly dark."""
    art = np.asarray(Image.open(TLA / 'blue_cave.png').convert('RGB')).astype(float)
    grey = (art * (.3, .59, .11)).sum(-1, keepdims=True)
    return Image.fromarray(np.clip(grey * (.34, .58, .60) + art * (.10, .06, .22) + (2, 0, 10), 0, 255).astype('uint8'))


def store(im, path):
    im = im.quantize(128, method=Image.Quantize.MEDIANCUT, kmeans=4, dither=Image.Dither.NONE)
    colours = (im.getpalette() + [0] * 384)[:384]
    im.putpalette([v // 8 * 8 for v in colours])
    im.save(path)


def main():
    store(picture(), OUT)
    store(deck(), OUT.with_name('nereth_deck.png'))
    store(shore(), OUT.with_name('nereth_shore.png'))
    store(sea_cave(), OUT.with_name('nereth_sea_cave.png'))


if __name__ == '__main__':
    main()
