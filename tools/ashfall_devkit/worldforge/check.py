"""Worldforge validators: geography rules and terrain quality, vanilla as baseline."""
import numpy as np
from scipy.ndimage import label, binary_fill_holes
from canon import CELL, SEA
from coast import collision_class, WATER

K = 8


def geography(cls, c, apojii_east, clearance_px=64):
    """A placement's land and halo must be SEA; its east edge west of Apojii's."""
    if any(type(c.get(k)) is not int or c[k] % CELL for k in ('x', 'z')):
        return ['placement origin must be aligned to the native world cell grid']
    if type(clearance_px) is not int or clearance_px < 0:
        return ['clearance must be a non-negative integer']
    core = c['landmass'].cells
    z0, x0 = c['z'] // CELL, c['x'] // CELL
    h, w = core.shape
    errors = []
    if z0 < 0 or x0 < 0 or z0 + h > cls.shape[0] or x0 + w > cls.shape[1]:
        return ['outside the world grid']
    if not core.any():
        return ['empty landmass']
    r = -(-clearance_px // CELL)
    if z0-r < 0 or x0-r < 0 or z0+h+r > cls.shape[0] or x0+w+r > cls.shape[1]:
        return ['clearance halo leaves the world grid']
    win = cls[z0-r:z0+h+r, x0-r:x0+w+r]
    pad = np.pad(core, r)
    if (win[pad] != SEA).any():
        errors.append('land overlaps non-sea (canon, rim, exterior or reserved)')
    if clearance_px:
        from scipy.ndimage import binary_dilation
        halo = binary_dilation(pad, np.ones((2*r+1, 2*r+1), bool))
        if (win[halo] != SEA).any():
            errors.append(f'within {clearance_px}px of non-sea')
    east = (x0 + np.nonzero(core.any(0))[0].max() + 1) * CELL
    if east >= apojii_east:
        errors.append(f'east edge {east} not west of Apojii ({apojii_east})')
    return errors


def terrain(model, lo, up):
    """Quality report for a block of cells (lower/upper word grids)."""
    ix = np.array([[model.index.get((int(a), int(b)), -1) for a, b in zip(r1, r2)]
                   for r1, r2 in zip(lo, up)])
    known = ix >= 0
    a, b = ix[:, :-1], ix[:, 1:]
    m = (a >= 0) & (b >= 0)
    bad_h = m & ~model.h[np.maximum(a, 0), np.maximum(b, 0)]
    a, b = ix[:-1], ix[1:]
    m = (a >= 0) & (b >= 0)
    bad_v = m & ~model.v[np.maximum(a, 0), np.maximum(b, 0)]
    col = np.zeros((lo.shape[0] * K, lo.shape[1] * K), np.uint8)
    col_ix = np.where(known, ix, model.ocean)
    col[:] = model.collision[col_ix].transpose(0, 2, 1, 3).reshape(col.shape)
    cc = collision_class(col)
    land = cc != WATER
    comp, _ = label(land)
    sizes = np.bincount(comp.ravel())[1:]
    specks = int((sizes < K * K).sum())
    holes = binary_fill_holes(land) & ~land
    hc, _ = label(holes)
    hs = np.bincount(hc.ravel())[1:]
    pinholes = int((hs < K * K).sum())
    # Rectangular seams: >=3 consecutive cell edges with all-land against all-water.
    seams = 0
    for g in (land, land.T):
        L = g.reshape(g.shape[0] // K, K, g.shape[1] // K, K)
        left, right = L[:, :, :-1, -1].all(1), L[:, :, 1:, 0].all(1)
        lw, rw = (~L[:, :, :-1, -1]).all(1), (~L[:, :, 1:, 0]).all(1)
        hard = (left & rw) | (lw & right)
        for col_ in hard.T:
            run = 0
            for v in col_:
                run = run + 1 if v else 0
                seams += run == 3
    cells = lo.size
    return dict(cells=int(cells), unknown_stacks=int((~known).sum()),
                nonnative_joins=int(bad_h.sum() + bad_v.sum()),
                nonnative_share=round(float(bad_h.sum() + bad_v.sum()) / max(1, bad_h.size + bad_v.size), 4),
                land_specks=specks, pinholes=pinholes, straight_seams=seams)


def vanilla_baseline(model, rect=(0, 0, 60, 60)):
    """The same report on a vanilla block, so generated scores have a reference."""
    lo, up = model.vanilla
    z0, x0, z1, x1 = rect
    return terrain(model, lo[z0:z1, x0:x1], up[z0:z1, x0:x1])
