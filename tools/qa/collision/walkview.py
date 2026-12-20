"""walkview - where can the leader really stand, drawn where he is seen (z minus ground height).
Usage: walkview.py MAP x,z [x,z ...] --out f.png
green = reachable; red = blocked cell whose artwork is identical to reachable ground (an invisible wall);
yellow = open but unreachable; purple = event cell. Also lists every event cell entered sideways and every
reachable cell on the map border without an event (walking off screen). STATIC evidence only."""
import argparse, collections, hashlib, sys
import core, sim
from PIL import ImageDraw

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('map'); ap.add_argument('starts', nargs='+'); ap.add_argument('--out'); ap.add_argument('--scale', type=int, default=2); ap.add_argument('--root')
    a = ap.parse_args(); m = core.Map(a.root, a.map)
    starts = [tuple(int(v) // 16 for v in s.split(',')) for s in a.starts]
    seen, _ = sim.reach(m, starts, strict=False)
    art = m.artwork().convert('RGB'); ev = lambda c: m.kind(m.cell(*c)) == 'event'
    H = lambda c: sim.ground_at(m, c[0] * 16 + 8, c[1] * 16 + 8) >> 16
    def box(c, h): x, z = c[0] * 16 - m.x0, c[1] * 16 - m.z0 - h; return (x, z, x + 16, z + 16)
    dig = lambda c, h: hashlib.md5(art.crop(box(c, h)).tobytes()).hexdigest()
    x0, z0, x1, z1 = m.x0 // 16, m.z0 // 16, (m.x0 + art.width) // 16, (m.z0 + art.height) // 16
    cells = [(x, z) for z in range(z0, z1) for x in range(x0, x1)]
    floor = collections.Counter(dig(c, H(c)) for c in seen if not ev(c))
    sus = []; open_unreached = []
    for c in cells:
        if c in seen: continue
        near = [n for n in ((c[0]+1,c[1]),(c[0]-1,c[1]),(c[0],c[1]+1),(c[0],c[1]-1)) if n in seen]
        k = m.kind(m.cell(*c))
        if k == 'walkable': open_unreached.append(c)
        if near and k == 'blocked':
            h = H(near[0])
            if floor[dig(c, h)] >= 2: sus.append((c, h))
    border = [c for c in seen if (c[0] <= x0 or c[1] <= z0 or c[0] >= x1 - 1 or c[1] >= z1 - 1) and not ev(c)]
    side = []
    for c in seen:
        if not ev(c): continue
        for d, (_, dx, dz) in sim.CARD.items():
            p = (c[0] - dx, c[1] - dz)
            if d in 'EW' and p in seen and not ev(p) and sim.edge(m, *p, d, False): side.append((p, d, c, m.cell(*c).get('behavior')))
    print(f'{m.label}: reach {len(seen)} invisible-wall {[(c) for c, _ in sus]} border {sorted(border)} open-unreached {len(open_unreached)} side-entry {side}')
    evs = collections.defaultdict(list)
    for c in cells:
        if ev(c): evs[m.cell(*c)['behavior']].append((c, c in seen))
    print('  events', {k: (len(v), sum(r for _, r in v), v[0][0]) for k, v in sorted(evs.items())})
    if a.out:
        s = a.scale; im = art.resize((art.width * s, art.height * s), 0); d = ImageDraw.Draw(im, 'RGBA')
        def mark(c, h, col): b = box(c, h); d.rectangle([v * s for v in b], fill=col, outline=(0, 0, 0, 70))
        for c in seen: mark(c, H(c), (170, 60, 255, 130) if ev(c) else (0, 255, 80, 75))
        for c in open_unreached: mark(c, H(c), (255, 230, 0, 90))
        for c, h in sus: mark(c, h, (255, 0, 0, 170))
        im.save(a.out)
if __name__ == '__main__': sys.exit(main())
