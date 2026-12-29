#!/usr/bin/env python3
"""The rope bridge at the end of the Cascade Grotto: the rock and water of grotto.py, and the bridge of the Lost Age's map 48, its planks and rails, long and old."""
import argparse
import numpy as np
from PIL import Image
import grotto as R
import rope_bridge_plan as P
from deepberth import art, recolour

R.use(P, 'rope_bridge')


def bridge():
    """posts, planks and posts again: the middle as often as it takes; the dark comes up between the planks"""
    a = art(48, (6, 7, 14, 17), (1,))[:, 32:96].copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); a[~((r > g) & (r > b + 40))] = 0
    a[:32][:, 20:44] = 0; a[128:, 16:48] = 0; x0, z0, z1 = P.BRIDGE; rows = (z1 - z0 + 1) * 16; mid = a[80:96]; mid = np.where((a[80:96, :, 3:] > 0), mid, 0)
    out = np.concatenate([a[16:32], a[32:48], np.tile(mid, ((rows - 64) // 16, 1, 1)), a[104:136]])
    lum = out[..., :3].astype(float) @ (.3, .59, .11); out[(lum < 118) & (np.arange(64) > 8) & (np.arange(64) < 55)] = 0
    k = out[..., 3] > 0; rail = np.zeros_like(k); rail[:, 5:12] = 1; rail[:, 52:59] = 1; wood = recolour(out, lambda h, l, s: (.07, .06 + l * .52, .30)); rope = recolour(out, lambda h, l, s: (.09, .10 + l * .80, .22)); out[k] = np.where(rail[..., None], rope, wood)[k]
    return out


def compose():
    im, move, m, t = R.compose(); x0, z0, z1 = P.BRIDGE; b = bridge(); s = np.zeros_like(im); R.D.over(s, b, x0 * 16, z0 * 16); im[s[..., 3] > 0] = s[s[..., 3] > 0]; m[z0:z1 + 1, x0 + 1:x0 + 3] = 1; return im, move, m, t


def write():
    from tla_import import MAPS as OUT
    from tla_pieces import Canvas, pack
    im, move, m, t = compose(); H, W = P.H, P.W; ev = np.where(m, 0, 255); x0, z0, z1 = P.BRIDGE
    for x, z in P.STONES + P.CRYSTALS: ev[z, x] = 255
    for x0_, top, foot in P.SCENERY: ev[:foot, x0_:x0_ + 3] = 255
    ev[z0:z0 + 2, [x0, x0 + 3]] = 255; ev[z1 - 1:z1 + 1, [x0, x0 + 3]] = 255; x, z = P.MOUTHS['out']; ev[z, x] = 2; ev[H - 1] = np.where(m[H - 1], 1, 255)
    im[(im[..., :3] == 0).all(-1)] = 0; c = Canvas(W, H); c.event = ev; c.tiles = R.D.tiles(im, np.zeros_like(im), rows=11); a = R.overlay(); q = np.zeros((H * 16, W * 16), np.uint8)
    for i, v in enumerate(R.SHADES): q[(a[..., :3] == v).all(-1) & (a[..., 3] > 0)] = i + 1
    for i, tile in enumerate(R.cut(q, 0)):
        if any(tile[0]): c.tiles[1][i // (W * 2), i % (W * 2)] = tile
    print(pack(c, 'fab_rope_bridge', 'Field_FabRopeBridge', 'Our own cave, from pieces of the Lost Age: tools/ashfall_devkit/map_factory/rope_bridge.py', (R.D.Mixed, R.Flow, R.D.source(91)), anims='games/tbs/src/map/fab_rope_bridge/tileset_anims.script.lz', split=True, first=R.cut(R.still() + 1, 1), first_high=[(q[0], ('flow', 0)) for q in R.falling()]))
    f = OUT / 'fab_rope_bridge'; R.animate(f); s = f / 'map.s'; s.write_text(s.read_text().replace(', 2, 1, 3, 1, 2, 2, 0, 0', ', 3, 2, 3, 1, 2, 2, 0, 0'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); args = ap.parse_args(); im, move, m, t = compose()
    if args.png: a = R.overlay(); out = im.copy(); k = a[..., 3] > 0; out[k] = a[k]; Image.fromarray(out[..., :3]).save(args.png)
    if args.write: write()
