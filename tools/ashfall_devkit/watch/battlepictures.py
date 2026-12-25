#!/usr/bin/env python3
"""Enemies' pictures as they stand in battle. (The author, 24 December 2026, of Jezera, for the third time: "it should match the width of the opposite side"; before that: "aligned", "breathes".)
    battlepictures.py [NAME ...] [--draw DIR]      exit 1 when something is found that battlepictures_known.json does not list
clipped  the picture runs into the edge of its frame along six dots or more: a wing or a weapon is cut off
jumps    standing, the feet slide sideways or lift by more than three dots between one breath and the next
sizes    seen from the front and from behind, one is more than a quarter taller than the other
wings    an enemy listed in WINGS whose two wings, standing and seen from the front, differ by more than two dots in reach from the middle of the body"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import waived
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; M = ROOT/'games/tbs/src/graphics/monster'; KNOWN = Path(__file__).with_name('battlepictures_known.json')
WINGS = {'jezera': (30, (8, 24))}                    # the column of the spine, and the rows the wings are spread in
def frames(p): a = np.array(Image.open(p)); w = a.shape[1]; return [a[i:i+w] for i in range(0, a.shape[0]-w+1, w)]
def standing(F):
    """front and back pictures take turns; the first three of each are the breath"""
    return [f for f in F[0:6:2]], [f for f in F[1:6:2]]
def feet(f):
    m = f > 0; r = np.nonzero(m.any(1))[0]
    if not len(r): return None
    b = r[-1]; c = np.nonzero(m[max(0, b-5):b+1].any(0))[0]; return b, (c[0]+c[-1])/2, b-r[0]+1
def check(p):
    out = []; F = frames(p); n = p.stem
    if re.search(r'_\d$', n): return out                    # a quarter of a larger picture
    for i, f in enumerate(F):
        m = f > 0
        if not m.any(): continue
        for side, q in (('left', m[:, 0]), ('right', m[:, -1]), ('top', m[0])):
            if q.sum() >= 6: out.append(f'clipped {n}: frame {i} is cut off on the {side}'); break
    A, B = standing(F)
    for who, S in (('front', A), ('back', B)):
        q = [feet(f) for f in S if (f > 0).any()]
        for a, b in zip(q, q[1:]):
            if abs(a[1]-b[1]) > 3 or abs(a[0]-b[0]) > 3: out.append(f'jumps   {n}: from the {who}, the feet move {abs(a[1]-b[1]):.0f} across and {abs(a[0]-b[0])} up or down'); break
    if A and B and feet(A[0]) and feet(B[0]):
        x, y = feet(A[0])[2], feet(B[0])[2]
        if max(x, y) > 1.25*min(x, y): out.append(f'sizes   {n}: {x} dots tall from the front, {y} from behind')
    if n in WINGS:
        s, (t, b) = WINGS[n]; c = np.nonzero((A[0][t:b] > 0).any(0))[0]; l, r = s-c[0], c[-1]-s
        if abs(l-r) > 2: out.append(f'wings   {n}: {l} dots to the left, {r} to the right')
    return out
def main(a):
    draw = None
    if '--draw' in a: i = a.index('--draw'); draw = Path(a[i+1]); draw.mkdir(parents=True, exist_ok=True); del a[i:i+2]
    known = json.loads(KNOWN.read_text()) if KNOWN.is_file() else []; out = [l for p in sorted(M.glob('*.png')) if not a or a == ['--accept'] or any(q in p.stem for q in a) for l in check(p)]
    if a == ['--accept']: waived.save(KNOWN, out); return 0
    new = [l for l in out if l not in known]; print('\n'.join(new) or f'every enemy stands whole ({len(out)} known)'); return bool(new)
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
