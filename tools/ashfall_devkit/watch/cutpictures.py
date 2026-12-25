#!/usr/bin/env python3
"""Pictures cut off in a straight line: half a tree, a cliff that stops at a square's edge, a stair with no side. (The author, 24 December 2026: "nytheria is still messed up"; "no visible tiles".)
A cut is a place where, along at least 13 of the 16 dots between two squares, the colours break hard, though neither square breaks like that just inside itself, and no map of the original
game has those two squares side by side; or where a patch of another colour simply ends on the line. What is a clean edge by nature (a wall's foot, a roof's end, a shore) the originals show many times, so those are learned and left alone.
    cutpictures.py [NAME ...] [--draw DIR] [--all]     cuts for every hundred squares, worst first; --draw outlines them; exit 1 when a map has more than KNOWN says"""
import collections, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import waived
import numpy as np
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/qa')]; KNOWN = Path(__file__).with_name('cutpictures_known.json')
from seamcheck import Pictures, ground, learn, names, viewer, maps, size
def sharp(im, way, floor):
    """for every line between two squares: how many of its 16 dots break hard, and harder than both squares do inside"""
    I = im.astype(int) if way == 0 else im.astype(int).swapaxes(0, 1); H, W = I.shape[:2]; d = np.abs(np.diff(I, axis=1)).sum(2)          # d[:, c-1] is the step onto column c
    c = np.arange(16, W, 16); e = d[:, c-1]; inside = np.maximum.reduce([d[:, c-2], d[:, c-3], d[:, c], d[:, c+1]]); hard = (e > floor) & (e > inside*1.6)
    n = hard.reshape(H//16, 16, -1).sum(1)
    # the other kind: a patch of ground of another colour that ends on the line, however soft each dot is
    m = lambda a, b: np.stack([I[:, c+k] for k in range(a, b)]).mean(0).reshape(H//16, 16, -1, 3).mean(1); L2, L1, R1, R2 = m(-8, -4), m(-4, 0), m(0, 4), m(4, 8); far = lambda a, b: np.abs(a-b).sum(2)
    n = np.maximum(n, np.where((far(L1, R1) > max(38, floor*.6)) & (far(L1, R1) > 2.5*np.maximum(far(L1, L2), far(R1, R2))) & ((d[:, c-1].reshape(H//16, 16, -1) > 20).sum(1) >= 13), 16, 0)); return n if way == 0 else n.T                                                                # [square row, line] for upright lines, [line, square column] for level ones
def cuts(P, d, seen):
    im, b = ground(P, d); N = names(b); H, W = len(N), len(N[0]); h = [[hash(q) for q in r] for r in N]; out = []; flat = lambda q: len(set(q)) < 2
    lum = im.astype(float) @ (.9, 1.2, .9); floor = float(np.clip(1.25*np.abs(np.diff(lum, axis=1))[:, 15::16].std(), 34, 90))      # a night's colours lie close together: what counts as hard follows the map
    for way in (0, 1):
        n = sharp(im, way, floor)
        for z, x in zip(*np.nonzero(n >= 13)):
            a, c = ((x, z), (x+1, z)) if way == 0 else ((x, z), (x, z+1)); A, B = N[a[1]][a[0]], N[c[1]][c[0]]
            if (way, h[a[1]][a[0]], h[c[1]][c[0]]) in seen or flat(A) or flat(B): continue
            out.append((way, int(a[0]), int(a[1]), int(n[z, x])))
    return out, im
def W0(n, share, k): return k if share <= 2 else 0          # a map not on the list may have two for every hundred squares
def main(a):
    draw = None; every = '--all' in a; keep = '--accept' in a; a = [q for q in a if q not in ('--all', '--accept')]
    if '--draw' in a: i = a.index('--draw'); draw = Path(a[i+1]); draw.mkdir(parents=True, exist_ok=True); del a[i:i+2]
    P = viewer.Project(str(ROOT)); seen, _ = learn(P); known = json.loads(KNOWN.read_text()) if KNOWN.is_file() else {}; rows = []; bad = 0
    for n, d in maps(P):
        if a and not any(q.lower() in n.lower() for q in a): continue
        out, im = cuts(P, d, seen); W, H = size(d); rows.append((100*len(out)/(W*H), len(out), n))
        if draw:
            from PIL import Image, ImageDraw
            I = Image.fromarray(im).resize((im.shape[1]*2, im.shape[0]*2), 0); g = ImageDraw.Draw(I)
            for way, x, z, k in out: g.line([(x*32+32, z*32), (x*32+32, z*32+32)] if way == 0 else [(x*32, z*32+32), (x*32+32, z*32+32)], fill=(255, 0, 0), width=3)
            I.save(draw/f'cut_{n}.png')
    for share, k, n in sorted(rows, reverse=True):
        over = k > known.get(n, W0(n, share, k)); bad |= over
        if over or every or a: print(f'{"LOOK AT" if over else "known  "} {n:42s} {k:4d} cuts, {share:.1f} for every hundred squares')
    if keep: waived.save(KNOWN, {**known, **{n: k for share, k, n in rows if n in known or k > W0(n, share, k)}}); return 0
    return bad
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
