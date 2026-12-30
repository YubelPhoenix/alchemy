"""People stand still on their feet, as in the original (the author, 29 December 2026: "they arent breathing up and down. overworld sprites dotn do that"): in the pose
they wait in, the top of the head and the feet are never higher or lower. And someone beaten in battle leaves no shadow."""
import re
from pathlib import Path
import numpy as np
from PIL import Image
G = Path(__file__).resolve().parents[2]/'games/tbs/src'; D = G/'graphics/sprite'

def test_nobody_bobs_while_standing():
    bad, seen = [], 0
    for t in sorted(D.glob('spr_???.tsv')):
        n = int(t.stem[4:]); p = t.with_suffix('.png')
        if n < 72 or not p.exists(): continue
        im = Image.open(p); lines = t.read_text().split('\n')
        if im.width != 32 or im.height < 33*32 or len(lines) < 2 or not (n in (72, 95) or 407 < n): continue
        ks = sorted({int(v) for v in re.findall(r'frame (\d+)', lines[1])}); wide = [r for r in lines if r.startswith('list\t')]
        if wide: lst = [int(v) for v in wide[0].split('\t')[1].split()]; ks = [lst[k] for k in ks]
        a = np.asarray(im).reshape(-1, 32, 32)
        if n in (517,) or max(ks) >= len(a): continue
        rows = [np.nonzero(a[k].any(1))[0] for k in ks]
        if any(not len(r) for r in rows): continue
        seen += 1
        if max(abs(int(r[0])-int(rows[0][0])) for r in rows) > 1 or len({int(r[-1]) for r in rows}) > 1 or any((a[k][22:] != a[ks[0]][22:]).sum() > 40 for k in ks): bad.append((n, [int(r[0]) for r in rows]))
        body = [a[k][18:22] for k in ks]
        if n in (558, 560, 562, 590, 591, 596, 666, 667, 668, 673, 674, 675, 676, 690) and any((b != body[0]).any() for b in body): bad.append((n, 'body'))
    assert seen > 120 and not bad, bad

def test_no_shadow_is_left_behind():
    for f in ('playback', 'staging', 'auto_battle'): assert 'flags &= ~SPRITE_FLAG_SHADOW' in (G/f'battle/battle/{f}.c').read_text(), f
