#!/usr/bin/env python3
"""Is every borrowed piece whole? A piece is cut where a drawn tile that was taken touches a drawn tile that was left behind.

Two tiles touch when both have colour on the edge between them. Layer 0 is ground and shadow and is left out of it.
`cuts(source, x, z, w, h, skip)` lists the places, in 8-pixel tiles of the source: (layer, taken, left behind, pixels that touched).
"""
import numpy as np
from tla_pieces import pixels


def cuts(s, x, z, w, h, skip=(), layers=(1, 2), least=2):
    taken = lambda X, Z: (x * 2 <= X < (x + w) * 2 and z * 2 <= Z < (z + h) * 2 and not any(a <= X - x * 2 < b and c <= Z - z * 2 < d for a, b, c, d in skip))
    def drawn(X, Z):
        """what is seen there above the ground: 8 by 8, true where there is colour"""
        o = np.zeros((8, 8), bool)
        for l in layers:
            t = s.tile(l, X, Z)
            if t:
                o |= pixels(t) > 0
        return o
    out = []
    for Z in range(z * 2, (z + h) * 2):
        for X in range(x * 2, (x + w) * 2):
            if not taken(X, Z):
                continue
            here = drawn(X, Z)
            for dx, dz, mine, theirs in ((1, 0, here[:, 7], 0), (-1, 0, here[:, 0], 1), (0, 1, here[7], 2), (0, -1, here[0], 3)):
                if taken(X + dx, Z + dz) or not mine.any():
                    continue
                there = drawn(X + dx, Z + dz)
                edge = (there[:, 0], there[:, 7], there[0], there[7])[theirs]
                n = int((mine & edge).sum())
                if n >= least:
                    out.append(((X, Z), (X + dx, Z + dz), n))
    return out


def whole(s, box, seeds, erase=(), layers=(1, 2), other=()):
    """One thing, entire: every drawn pixel joined to one of the `seeds` (pixels of the source) inside `box` (squares), and nothing else.

    `erase` are pixel boxes of something else that touches it, `other` tiles that belong to something else. Fails if the thing goes on past the box. Returns {(layer, X, Z): tile}."""
    from scipy.ndimage import label
    x0, z0, x1, z1 = (v * 16 for v in box)
    m = np.zeros((len(layers), z1 - z0 + 16, x1 - x0 + 16), bool)                      # with a tile of margin all round
    for n, l in enumerate(layers):
        for Z in range(z0 // 8 - 1, z1 // 8 + 1):
            for X in range(x0 // 8 - 1, x1 // 8 + 1):
                t = s.tile(l, X, Z) if X >= 0 and Z >= 0 else None
                if t and t not in other:
                    m[n, Z * 8 - z0 + 8:Z * 8 - z0 + 16, X * 8 - x0 + 8:X * 8 - x0 + 16] = pixels(t) > 0
    for a, b, c, d in erase:
        m[:, max(0, b - z0 + 8):max(0, d - z0 + 8), max(0, a - x0 + 8):max(0, c - x0 + 8)] = False
    lab, _ = label(m.any(0), np.ones((3, 3)))
    ids = {int(lab[z - z0 + 8, x - x0 + 8]) for x, z in seeds}
    assert 0 not in ids, ('nothing drawn at a seed', [(x, z) for x, z in seeds if not lab[z - z0 + 8, x - x0 + 8]])
    keep = np.isin(lab, list(ids))
    rim = keep.copy()
    rim[8:-8, 8:-8] = False
    assert not rim.any(), ('cut by the box', [(int(x) + x0 - 8, int(z) + z0 - 8) for z, x in np.argwhere(rim)[:4]])
    out = {}
    for n, l in enumerate(layers):
        for Z in range(z0 // 8, z1 // 8):
            for X in range(x0 // 8, x1 // 8):
                t = s.tile(l, X, Z)
                k = (keep & m[n])[Z * 8 - z0 + 8:Z * 8 - z0 + 16, X * 8 - x0 + 8:X * 8 - x0 + 16]
                if t and k.any():
                    out[l, X, Z] = (np.where(k, pixels(t), 0).astype(np.uint8).tobytes(), t[1])
    return out


def one_tile(under, over, look):
    """Two tiles as one, `over` lying on `under`, in whichever of their palettes comes nearer. `look(key)` gives a palette as it is shown.

    Returns the tile and the largest error of a colour in it (0 to 255)."""
    a, b = pixels(under), pixels(over)
    A, B = np.array(look(under[1]), float), np.array(look(over[1]), float)
    seen, lit = np.where((b > 0)[..., None], B[b], A[a]), (a > 0) | (b > 0)
    best = None
    for t, P in ((under, A), (over, B)):
        far = np.abs(seen[:, :, None] - P[None, None, 1:]).max(-1)
        e = far.min(-1)[lit].max()
        if best is None or e < best[0]:
            best = (e, np.where(lit, far.argmin(-1) + 1, 0), t[1])
    return (best[1].astype(np.uint8).tobytes(), best[2]), int(best[0])
