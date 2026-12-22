"""edgescan - invisible walls BETWEEN two reachable cells, and hidden slopes, that walkview cannot see (STATIC evidence).
Usage: edgescan.py MAP x,z [x,z ...] [--json f]
barrier   = both cells reachable and drawn as open floor, yet the actor cannot step across (NYT-01, 21 December 2026)
one-way   = the step works in one direction only
slope     = a sloped cell whose artwork is also used by flat floor, so the player cannot see the incline
phantom   = blocked cell beside a reachable one whose picture is at least 80% plain ground colours
Heights are in pixels."""
import argparse, collections, hashlib, json
import core, sim

def reach(m, starts):
    """sim.reach, except that nothing is entered from an event cell: a door takes the player away, so the black behind it
    is not reachable (Hollow Roots' false 'walk off the map', 22 December 2026)."""
    seen = set(starts); q = collections.deque(starts); first = set(starts)
    while q:
        c = q.popleft()
        if c not in first and m.kind(m.cell(*c)) == 'event': continue
        for d, (_, dx, dz) in sim.CARD.items():
            n = (c[0]+dx, c[1]+dz)
            if n not in seen and m.in_bounds(*n) and sim.edge(m, *c, d, False): seen.add(n); q.append(n)
    return seen

def scan(m, starts):
    seen = reach(m, starts)
    art = m.artwork().convert('RGB'); H = lambda c: sim.ground_at(m, c[0]*16+8, c[1]*16+8) >> 16
    ev = lambda c: m.kind(m.cell(*c)) == 'event'
    def dig(c, h=None):
        h = H(c) if h is None else h; x, z = c[0]*16-m.x0, c[1]*16-m.z0-h
        return hashlib.md5(art.crop((x, z, x+16, z+16)).tobytes()).hexdigest()
    sloped = lambda c: m.kind(m.cell(*c)) == 'elevation'
    flat = collections.Counter(dig(c) for c in seen if not ev(c) and not sloped(c))
    barrier, oneway = [], []
    for c in sorted(seen):
        for d, back in (('E', 'W'), ('S', 'N')):
            _, dx, dz = sim.CARD[d]; n = (c[0]+dx, c[1]+dz)
            if n not in seen or ev(c) or ev(n): continue
            a, b = sim.edge(m, *c, d, False), sim.edge(m, *n, back, False)
            if a and b: continue
            row = dict(a=c, b=n, heights=(H(c), H(n)))
            (oneway if a != b else barrier).append(row)
    slope = [dict(cell=c, height=H(c)) for c in sorted(seen) if sloped(c) and flat[dig(c)] >= 2]
    # ground colours: those covering most of the reachable flat floor
    def tile(c, h): x, z = c[0]*16-m.x0, c[1]*16-m.z0-h; return list(art.crop((x, z, x+16, z+16)).getdata())
    tally = collections.Counter(p for c in seen if not ev(c) and not sloped(c) for p in tile(c, H(c))); total = sum(tally.values()); ground = set(); run = 0
    for col, n in tally.most_common():
        if run > .93 * total: break
        ground.add(col); run += n
    phantom = {}
    for c in seen:
        for d, (_, dx, dz) in sim.CARD.items():
            n = (c[0]+dx, c[1]+dz)
            if n in seen or not m.in_bounds(*n) or m.kind(m.cell(*n)) != 'blocked' or ev(c): continue
            f = sum(p in ground for p in tile(n, H(c))) / 256
            if f >= .8: phantom[n] = max(phantom.get(n, (0, 0)), (round(f, 2), H(c)))
    return dict(map=m.label, phantom=[dict(cell=k, open=v[0], height=v[1]) for k, v in sorted(phantom.items())], reachable=len(seen), barrier=barrier, oneway=oneway, slope=slope)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('map'); ap.add_argument('starts', nargs='+'); ap.add_argument('--root'); ap.add_argument('--json')
    a = ap.parse_args(); m = core.Map(a.root, a.map); r = scan(m, [tuple(int(v)//16 for v in s.split(',')) for s in a.starts])
    print(f"{r['map']}: reachable {r['reachable']} barrier {len(r['barrier'])} one-way {len(r['oneway'])} hidden-slope {len(r['slope'])} phantom {len(r['phantom'])}")
    for k in ('barrier', 'oneway', 'slope', 'phantom'):
        for q in r[k]: print(' ', k, q)
    if a.json: open(a.json, 'w').write(json.dumps(r, indent=1))
