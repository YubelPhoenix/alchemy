"""Worldforge landmass sources and placement on the canonical class grid.

A Landmass is three boolean rasters in 4 px samples (land, mountain, forest),
sized to whole 32 px cells. Placement only uses SEA cells; the landmass plus its
clearance halo must lie entirely in SEA, its east edge west of Apojii's, and the
remaining interior ocean must stay connected.
"""
from dataclasses import dataclass
import numpy as np
from scipy.ndimage import (binary_dilation, binary_erosion, distance_transform_edt,
                           label, zoom)
from scipy.signal import fftconvolve
from canon import CELL, SEA

S = 4          # px per collision sample
K = CELL // S  # samples per cell


@dataclass
class Landmass:
    name: str
    land: np.ndarray
    mountain: np.ndarray
    forest: np.ndarray

    @property
    def cells(self):
        h, w = self.land.shape
        return self.land.reshape(h // K, K, w // K, K).any((1, 3))

    def transformed(self, rot=0, mirror=False, scale=1.0):
        def f(a):
            if scale != 1.0:
                a = zoom(a.astype(np.uint8), scale, order=0).astype(bool)
            if mirror:
                a = a[:, ::-1]
            a = np.rot90(a, rot)
            h, w = a.shape
            return np.pad(a, ((0, -h % K), (0, -w % K)))
        return Landmass(self.name, f(self.land), f(self.mountain), f(self.forest))


def from_shape(name, w, h, i):
    """One of naval_continents' authored silhouettes (0 Varethia-style, 1 Namaris)."""
    from naval_continents import shape
    x = (np.arange(0, w, S) + 2 - w / 2) / (w / 2)
    z = (np.arange(0, h, S) + 2 - h / 2) / (h / 2)
    xx, zz = np.meshgrid(x, z)
    f, m, forest = shape(i, xx, zz)
    land = f > 0
    inland = distance_transform_edt(land) * S > 96
    mountain = (m > 0) & inland
    return Landmass(name, land, mountain, (forest > 0) & inland & ~mountain)


def from_image(name, path):
    """Import a design: PNG/NPY, 1 sample = 4 px. Colours: water dark, land light,
    green forest, brown/grey mountain (RGB) or a plain mask."""
    from PIL import Image
    a = np.load(path) if str(path).endswith('.npy') else np.asarray(Image.open(path).convert('RGB'))
    if a.ndim == 2:
        land = a > 0
        return Landmass(name, land, np.zeros_like(land), np.zeros_like(land)).transformed()
    r, g, b = (a[..., i].astype(int) for i in range(3))
    land = (r + g + b) > 180
    forest = land & (g > r + 30) & (g > b + 30)
    mountain = land & ~forest & (abs(r - g) < 25) & (r < 170)
    return Landmass(name, land, mountain, forest).transformed()


def split(lm, pieces, channel_px=96, seed=0):
    """Cut a landmass into an archipelago: k-means on land samples, then open a
    navigable channel of channel_px between neighbouring pieces."""
    zs, xs = np.nonzero(lm.land)
    pts = np.c_[zs, xs].astype(float)
    rng = np.random.default_rng(seed)
    cent = pts[rng.choice(len(pts), pieces, replace=False)]
    for _ in range(25):
        own = ((pts[:, None] - cent[None]) ** 2).sum(-1).argmin(1)
        cent = np.array([pts[own == i].mean(0) for i in range(pieces)])
    lab = np.zeros(lm.land.shape, int)
    lab[zs, xs] = own + 1
    half = channel_px / 2 / S
    out = []
    for i in range(1, pieces + 1):
        others = (lab > 0) & (lab != i)
        keep = (lab == i) & (distance_transform_edt(~others) > half)
        comp, n = label(keep)
        if n > 1:
            keep = comp == np.bincount(comp.ravel())[1:].argmax() + 1
        zz, xx = np.nonzero(keep)
        sl = np.s_[zz.min():zz.max() + 1, xx.min():xx.max() + 1]
        out.append(Landmass(f'{lm.name}-{i}', keep[sl], lm.mountain[sl] & keep[sl],
                            lm.forest[sl] & keep[sl]).transformed())
    return out


def _valid(free, halo):
    bad = fftconvolve((~free).astype(float), halo[::-1, ::-1].astype(float), mode='valid')
    return np.rint(bad) == 0


def place(cls, lm, *, clearance_px=64, apojii_east=None, near=None, top=8,
          rotations=(0, 1, 2, 3), mirrors=(False, True), scales=(1.0,),
          min_spacing_px=512, free=None, pull_px=64):
    """Return up to `top` distinct validated placements, best first.

    Score: smallest distance from the landmass to non-sea (px), minus a small
    pull toward `near` (x, z px) when given. Each result carries the transform
    so the placement is exactly reproducible."""
    free = (cls == SEA) if free is None else free
    r = -(-clearance_px // CELL)
    clear = distance_transform_edt(free) * CELL
    sea_lab, _ = label(free)
    main = np.bincount(sea_lab.ravel())[1:].argmax() + 1
    results = []
    for scale in scales:
        for mirror in mirrors:
            for rot in rotations:
                t = lm.transformed(rot, mirror, scale)
                core = t.cells
                halo = binary_dilation(np.pad(core, r), np.ones((2 * r + 1,) * 2))
                ok = _valid(free, halo)
                zs, xs = np.nonzero(ok)
                if apojii_east is not None:
                    east = (np.nonzero(core.any(0))[0].max() + 1) * CELL
                    keep = (xs + r) * CELL + east <= apojii_east - clearance_px
                    zs, xs = zs[keep], xs[keep]
                if not len(zs):
                    continue
                step = max(1, len(zs) // 3000)
                cz, cx = np.nonzero(core)
                for z, x in zip(zs[::step], xs[::step]):
                    z0, x0 = z + r, x + r
                    d = float(clear[cz + z0, cx + x0].min()) - CELL / 2
                    pull = 0.0
                    if near is not None:
                        mz, mx = (z0 + core.shape[0] / 2) * CELL, (x0 + core.shape[1] / 2) * CELL
                        pull = np.hypot(mx - near[0], mz - near[1]) / pull_px
                    results.append((d - pull, d, int(x0 * CELL), int(z0 * CELL), rot, mirror, scale, t, halo, z, x))
    results.sort(key=lambda s: -s[0])
    chosen = []
    for score, d, x, z, rot, mirror, scale, t, halo, hz, hx in results:
        if any(np.hypot(x - c['x'], z - c['z']) < min_spacing_px for c in chosen):
            continue
        # Interior ocean must remain one body: nothing cut off from the main sea.
        rest = free.copy()
        rest[hz:hz + halo.shape[0], hx:hx + halo.shape[1]] &= ~halo
        lab2, _ = label(rest)
        main2 = np.bincount(lab2[sea_lab == main].ravel())[1:].argmax() + 1
        cut = int(((sea_lab == main) & rest & (lab2 != main2)).sum())
        if cut:
            continue
        h, w = t.land.shape
        chosen.append(dict(name=lm.name, x=x, z=z, width=w * S, height=h * S, rotation=rot * 90,
                           mirror=bool(mirror), scale=scale, clearance_px=round(d),
                           land_px2=int(t.land.sum()) * S * S, landmass=t))
        if len(chosen) == top:
            break
    return chosen


def mark(free, c, clearance_px=64):
    """Remove a placed landmass and its halo from the free mask (for archipelagos)."""
    r = -(-clearance_px // CELL)
    core = c['landmass'].cells
    halo = binary_dilation(np.pad(core, r), np.ones((2 * r + 1,) * 2))
    z, x = c['z'] // CELL - r, c['x'] // CELL - r
    out = free.copy()
    zz, xx = np.nonzero(halo)
    keep = (zz + z >= 0) & (xx + x >= 0) & (zz + z < free.shape[0]) & (xx + x < free.shape[1])
    out[zz[keep] + z, xx[keep] + x] = False
    return out


def archipelago(cls, pieces, *, clearance_px=96, apojii_east=None, near=None, pull_px=8):
    """Greedy: largest piece first, each further piece pulled toward the group."""
    free = cls == SEA
    placed = []
    for p in sorted(pieces, key=lambda p: -p.land.sum()):
        anchor = near
        if placed:
            anchor = (np.mean([c['x'] + c['width'] / 2 for c in placed]),
                      np.mean([c['z'] + c['height'] / 2 for c in placed]))
        got = place(cls, p, clearance_px=clearance_px, apojii_east=apojii_east,
                    near=anchor, top=1, free=free, pull_px=pull_px)
        if not got:
            continue
        placed.append(got[0])
        free = mark(free, got[0], clearance_px)
    return placed


def erode_check(lm):
    """Landmass sanity: one main walkable body and no sub-cell slivers."""
    core = binary_erosion(lm.land, np.ones((3, 3)))
    comp, n = label(lm.land)
    sizes = np.bincount(comp.ravel())[1:]
    return dict(components=int(n), largest_share=float(sizes.max() / sizes.sum()) if n else 0.0,
                sliver_samples=int((lm.land & ~binary_dilation(core, np.ones((3, 3)))).sum()))
