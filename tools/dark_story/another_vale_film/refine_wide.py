"""Remap the approved R628 wide-shot ridge, leaving all house pixels intact.

Uses the original native palette/tile data, not generated replacement art.
Run from any directory; reads the fixed R628 checkpoint for reproducibility.
"""
from pathlib import Path
import subprocess
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
ART = Path('games/tbs/src/graphics/another_vale_film')
BASE = '08d4dc325f'


def original(name):
    return subprocess.check_output(['git', 'show', f'{BASE}:{ART / (name + ".gfx")}'], cwd=ROOT)


def rgb5(palette):
    return np.stack((palette & 31, palette >> 5 & 31, palette >> 10 & 31), axis=-1).astype(float)


def pack(rgb):
    rgb = np.clip(np.round(rgb), 0, 31).astype('<u2')
    return rgb[:, 0] | rgb[:, 1] << 5 | rgb[:, 2] << 10


def refine():
    pixels = np.frombuffer(original('fgB_til'), np.uint8).reshape(20, 30, 8, 8).transpose(0, 2, 1, 3).reshape(160, 240).copy()
    warm = np.frombuffer(original('fgB_palA'), '<u2')
    cold = np.frombuffer(original('fgB_palB'), '<u2')
    assert len(warm) == len(cold) == 175
    yy, xx = np.mgrid[:160, :240]
    # Restrict the remap to the distant ridge. Transparent sky, houses,
    # the pond and foreground below the ridge retain their original indices.
    mask = (pixels >= 85) & (yy < 46)
    top = np.argmax(pixels != 0, axis=0)
    depth = np.clip((yy - top) / np.maximum(46 - top, 1), 0, 1)
    texture = (.55 * np.sin(xx / 12 + yy / 18) + .25 * np.sin(xx / 5.2 - yy / 9))
    w = np.array([5.4, 3.2, 3.3]) + depth[..., None] * np.array([2.6, 2.4, 2.3]) + texture[..., None] * .6
    c = np.array([5.4, 5.3, 5.7]) + depth[..., None] * np.array([2.2, 2.2, 2.4]) + texture[..., None] * .55
    # Blend back into the original foreground ground texture near its edge.
    t = np.clip((yy - 32) / 14, 0, 1)[..., None]
    w = w * (1 - t) + rgb5(warm)[pixels] * t
    c = c * (1 - t) + rgb5(cold)[pixels] * t
    sample = np.concatenate((w[mask], c[mask]), axis=-1)
    # Deterministic paired palette clustering, preserving 200 as sky reserve.
    order = np.argsort(sample.sum(axis=1))
    centres = sample[order[np.linspace(0, len(order)-1, 25).astype(int)]].copy()
    for _ in range(20):
        idx = ((sample[:, None] - centres[None]) ** 2).sum(axis=-1).argmin(axis=1)
        for k in range(25):
            if np.any(idx == k):
                centres[k] = sample[idx == k].mean(axis=0)
    wa, ca = pack(centres[:, :3]), pack(centres[:, 3:])
    idx = ((sample[:, None] - np.concatenate((rgb5(wa), rgb5(ca)), axis=-1)[None]) ** 2).sum(axis=-1).argmin(axis=1)
    pixels[mask] = 175 + idx
    (ROOT / ART / 'fgB_til.gfx').write_bytes(pixels.reshape(20, 8, 30, 8).transpose(0, 2, 1, 3).tobytes())
    (ROOT / ART / 'fgB_palA.gfx').write_bytes(np.concatenate((warm, wa)).astype('<u2').tobytes())
    (ROOT / ART / 'fgB_palB.gfx').write_bytes(np.concatenate((cold, ca)).astype('<u2').tobytes())
    # Reduce the overly bright central vortex without altering the sky shape.
    sky = np.frombuffer(original('sw_palA'), '<u2').copy()
    rgb = rgb5(sky)
    rgb[1:] = rgb[1:] * np.array([.78, .93, .97])
    (ROOT / ART / 'sw_palA.gfx').write_bytes(pack(rgb).tobytes())


if __name__ == '__main__':
    refine()
