#!/usr/bin/env python3
"""The places on the two world maps: is any too near another, or standing in the middle of a road? (The author, 24 December 2026: "mournhollow blackmere and ossuary are way too close",
"the ossuary shouldnt be in the middle of the road".)
    places.py [--tree DIR]       DIR: another copy of the repository; exit 1 when something is found
road is allowed where it is named in ON_THE_ROAD
near  one of our places within 100 dots of any other place, so close that the pictures all but touch. The original's own pairs are left alone, and so is what NEAR_ON_PURPOSE names
road  road runs up to a place from two opposite sides, so that the road goes through it"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import waived
import numpy as np
ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(Path(__file__).parent))
OURS = ('ALDERWATCH', 'NORTHROAD', 'BLACKMERE', 'OSSUARY', 'MOURNHOLLOW', 'OBSERVATORY', 'MOONLIGHT', 'AQUEDUCT', 'RIFT_MONOLITH')
BY_PLACE = {(7530, 1098): 'VEILREST', (7478, 1750): 'PARISH'}
ON_THE_ROAD = {'NORTHROAD': 'a waystation is a house on a road', 'PASSAGE': 'the way up'}
NEAR_ON_PURPOSE = {frozenset(p): why for p, why in {('RIFT_MONOLITH', 'VILLAGE 5678,1200'): 'the monolith comes up beside Vale; that is the story', ('NORTHROAD', 'SNOWY_VILLAGE 5928,270'): 'the last house before Imil', ('AQUEDUCT', 'CAVE 6920,1664'): 'the aqueduct starts at the cave its water comes from'}.items()}
def weyard(t):
    s = (t/'games/tbs/src/scene/world_map.c').read_text(); D = {k: int(v) for k, v in re.findall(r'^#define (\w+_[XZ]) (\d+)$', s, re.M)}
    b = s.split('gWorldMapActorTemplates[] = {')[1].split('SCENE_TABLE_END')[0]; out = []; val = lambda q: int(q) if q.isdigit() else D[q]
    for sprite, x, z in re.findall(r'\{\s*(SPRITE_WORLD_MAP_\w+),[^{}]*?PIXELS\((\w+)\), 0, PIXELS\((\w+)\)', b):
        p = (val(x), val(z)); n = BY_PLACE.get(p) or (x[:-7] if x.endswith('_ICON_X') else x[:-2] if x.endswith('_X') else next((o for o in OURS if o in sprite and sprite != 'SPRITE_WORLD_MAP_OBSERVATORY'), f'{sprite[17:]} {p[0]},{p[1]}'))
        if 'BRIDGE' in sprite or 'BARRICADE' in sprite: continue
        out.append((n, *p, n in OURS or n in BY_PLACE.values()))
    return out
def nereth(t):
    s = (t/'games/tbs/src/scene/lower_world.c').read_text(); D = {k: int(v) for f in [t/'games/tbs/src/scene/lower_world.c', t/'games/tbs/src/scene/lower_world_light.inc', *(t/'games/tbs/include').glob('*.h')] if f.is_file() for k, v in re.findall(r'^#define (\w+_[XZ]) \(?(\d+)\)?', f.read_text(), re.M)}
    return [(x[:-2], D[x], D[z], True) for x, z in re.findall(r'^    PLACE\(\w+, (\w+), (\w+),', s, re.M) if x in D and z in D]
def through(im, x, z, far=32):
    """does trodden ground (pale sand, orange earth) that touches a place at (x, z) of the drawn map leave it on two opposite sides?"""
    from scipy.ndimage import binary_dilation, label
    c = im[max(0, z-far):z+far+1, x-far:x+far+1].astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]; way = ((r > 225) & (g > 205) & (b < 215)) | ((r > 190) & (g > 105) & (g < 155) & (b < 115))
    q, p = np.indices(way.shape); q, p = q-min(z, far), p-far; d = np.hypot(q, p); parts, n = label(binary_dilation(way, iterations=2) & (d <= far)); arms = []
    for k in range(1, n+1):
        m = parts == k
        if d[m].min() > 11: continue
        ends, e = label(m & (d > far-8)); arms += [np.degrees(np.arctan2(q[ends == i].mean(), p[ends == i].mean())) for i in range(1, e+1) if 20 < (ends == i).sum() < 260]
    return [(round(a), round(e)) for i, a in enumerate(arms) for e in arms[i+1:] if abs((a-e+180) % 360-180) > 110]
def check(t):
    import beforeafter as B
    out = []
    for name, world, P, off in (('Weyard', 'world', weyard(t), 0), ('Nereth', 'lower_world', nereth(t), 5120)):
        for i, (a, x, z, ours) in enumerate(P):
            for b, u, w, also in P[i+1:]:
                d = ((x-u)**2+(z-w)**2)**.5
                if (ours or also) and d < 100 and frozenset((a, b)) not in NEAR_ON_PURPOSE: out.append(f'near  {name}: {a} and {b} are {d:.0f} dots apart')
        try: im = B.world(t, world, day=True)
        except FileNotFoundError: continue
        for a, x, z, ours in P:
            if ours and a not in ON_THE_ROAD and through(im, (x-off)//2, z//2): out.append(f'road  {name}: the road goes through {a}')
    return out
def main(a):
    known = Path(__file__).with_name('places_known.json'); t = Path(a[1]) if a[:1] == ['--tree'] else ROOT; out = check(t)          # --known: only what is not on the list of things to put right
    if a == ['--accept']: waived.save(known, out); return 0
    if a == ['--known']: out = [l for l in out if l not in json.loads(known.read_text())]
    print('\n'.join(out) or 'every place has room, and none stands in a road'); return bool(out)
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
