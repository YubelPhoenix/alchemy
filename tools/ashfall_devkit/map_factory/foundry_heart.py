#!/usr/bin/env python3
"""The room at the end of the Mirror-Foundry, where the pipes from the outer streets come together (docs/namaris-story.md, part six). Same stone and pipes as foundry.py.
`foundry_heart.py --png OUT.png [--write]`"""
import argparse
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
import deepberth as D
import foundry as F

W, H = 21, 19; art, recolour = D.art, D.recolour; MID = (168, 104)          # the middle of the works, in pixels
RUNS = [((168, 48), MID), ((40, 104), MID), (MID, (296, 104)), ((72, 48), (72, 104)), ((264, 48), (264, 104)), ((104, 104), (104, 168)), ((232, 104), (232, 168)), ((40, 168), (104, 168)), ((232, 168), (296, 168))]


def furniture():
    """(picture, square x, the lowest square it stands on)"""
    from bleakwatch_rooms import CRATE, KEG
    from tla_import import Place
    from weighhouse import alone, piece
    f = Place(252, 0, 0, 64, 64); s = lambda h, l, s_: (.07, l * .52, .40); crate, keg = recolour(alone(piece(f, *CRATE)), s), recolour(alone(piece(f, *KEG)), s)
    return [(crate, 1, 14), (keg, 3, 15), (keg, 1, 15), (keg, 2, 12), (crate, 17, 15), (crate, 18, 13), (keg, 16, 15), (keg, 1, 4), (keg, 19, 4), (keg, 18, 4)]


def compose():
    low = np.zeros((H * 16, W * 16, 4), np.uint8); low[..., 3] = 255; low[..., :3] = (8, 8, 16); b = F.brick()
    f = recolour(np.tile(art(196, (16, 16, 18, 18)), (8, 10, 1)), F.iron); low[48:256, 16:320] = f[:208, :304]; low[256:H * 16, 144:192] = f[:H * 16 - 256, :48]; low[48:54, 16:320, :3] = (low[48:54, 16:320, :3] * .55).astype(np.uint8)
    for x in range(1, 20, 3): w = min(3, 20 - x) * 16; low[:48, x * 16:x * 16 + w] = b[:, :w]
    for x in (32, 112, 216, 296): F.panel(low, x - 6, 8, 32, False)
    hot = np.zeros_like(low); v, h = art(259, (11, 18, 12, 19)), art(259, (14, 25, 15, 26))
    for (x0, z0), (x1, z1) in RUNS:
        if x0 == x1:
            for z in range(z0 - (8 if z0 > 48 else 0), z1 + 8, 16): n = min(16, z1 + 8 - z); hot[z:z + n, x0 - 8:x0 + 8] = v[:n]
        else:
            for x in range(x0 - 8, x1 + 8, 16): n = min(16, x1 + 8 - x); hot[z0 - 8:z0 + 8, x:x + n] = h[:, :n]
    c = hot[..., :3].astype(int); hot[(hot[..., 3] > 0) & (c[..., 2] > c[..., 0] + 24)] = 0; hot = recolour(hot, F.ember); on = hot[..., 3] > 0; Z, X = np.mgrid[:H * 16, :W * 16]; r = np.hypot(X - MID[0] + .5, (Z - MID[1] + .5) * 1.25)
    warm = np.round(np.clip(1 - distance_transform_edt(~on) / 18, 0, 1) * 4) / 4; core = np.round(np.clip(1.3 - r / 90, 0, 1) * 4) / 4
    g = low[..., :3].astype(float); g = g * (.42 + .30 * core)[..., None] + np.array((150, 74, 20)) * (.34 * warm + .30 * core)[..., None] * (g.mean(-1, keepdims=True) / 110 + .2); low[..., :3] = g.clip(0, 248).astype(int) // 8 * 8; low[on] = hot[on]
    # the works themselves: a round pit of iron with the fire of the outer streets in it, under a grating
    ring = (r < 38) & (r >= 30); low[ring, :3] = (72, 72, 88); low[(r < 38) & (r >= 36), :3] = (136, 136, 152); low[(r < 31) & (r >= 29), :3] = (24, 16, 24); pit = r < 29; k = np.clip(1.15 - r / 34, 0, 1); k = np.round(k * 5) / 5; low[pit, :3] = (np.array((120, 24, 8)) * (1 - k[..., None]) + np.array((255, 224, 120)) * k[..., None])[pit].astype(int) // 8 * 8
    bars = pit & ((X - MID[0]) % 9 < 2); low[bars, :3] = (48, 32, 32); bars = pit & ((Z - MID[1]) % 9 < 2); low[bars, :3] = (64, 40, 40)
    for x in (16, 317): low[48:256, x:x + 3, :3] = (16, 16, 24)
    low[253:256, 16:144, :3] = low[253:256, 192:320, :3] = (16, 16, 24); ev = np.full((H, W), 255); ev[3:16, 1:20] = 0; ev[16:, 9:12] = 0; ev[H - 1, 9:12] = 1
    for what, x, z in furniture():                                       # what was left along the walls when the fires were lit
        a = what; h, w = a.shape[:2]; dim = a.copy(); m = a[..., 3] > 0; Zc = z * 16 + 16 - h; Xc = x * 16; q = low[Zc:Zc + h, Xc:Xc + w]; q[m] = dim[m]; ev[z - (h > 24):z + 1, x:x + -(-w // 16)] = 255
    for z in range(H):
        for x in range(W):
            if (r[z * 16:z * 16 + 16, x * 16:x * 16 + 16] < 38).mean() > .35: ev[z, x] = 255
    low[..., 3] = 255; return low, ev


if __name__ == '__main__':
    D.W, D.H = W, H; p = argparse.ArgumentParser(description=__doc__); p.add_argument('--png'); p.add_argument('--write', action='store_true'); a = p.parse_args(); low, ev = compose(); D.W, D.H = W, H
    if a.png: Image.fromarray(low[..., :3]).resize((W * 48, H * 48), 0).save(a.png)
    if a.write:
        from tla_pieces import Canvas, pack
        c = Canvas(W, H); c.event = ev; c.tiles = D.tiles(low, np.zeros_like(low), 13); print(pack(c, 'fab_foundry_heart', 'Field_FabFoundryHeart', 'Our own room, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/foundry_heart.py', (D.Mixed, D.source(196)), recolour=lambda key, n, v: list(v)))
