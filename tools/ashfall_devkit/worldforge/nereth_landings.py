"""Can the ship reach, land on and re-board each of Nereth's six lands? Current map, current beach rule (NavalPilot_BeachLane
inside the lower world), current codec. STATIC: a pass here still needs a sailed proof in the running game.
Usage: nereth_landings.py [--json f] [--png f]      exit 1 when a land has no usable beach"""
import argparse, json, re, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import label
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/worldforge'), str(ROOT/'tools/ashfall_devkit/runner')]
SRC = (ROOT/'docs/round617-evidence/audit.py').read_text().split("lanes=[]; current=[]")[0]          # the R617 decoder and masks
LANDS = ('Hollow Lands', 'Varethia', 'Zealandia', 'Drowned Reach', 'Namaris', 'Obsidian Expanse')

def codec(x, z, d):
    """NerethBeach_Encode then _Decode, as the header writes them"""
    W, LX, LZ, G = 2304, 632, 824, 1048576; a, b = (x-5120)//4, z//4
    if LX <= a < LX+512 and LZ <= b < LZ+512: code = (a-LX) | (b-LZ) << 9 | d << 18
    else:
        skip = 0 if b < LZ else 262144 if b >= LZ+512 else (b-LZ)*512 + (512 if a >= LX+512 else 0); code = G + (b*W+a-skip)*4 + d
    if code < G: r = (LX + (code & 511), LZ + (code >> 9 & 511), code >> 18)
    else:
        k, q = (code-G)//4, (code-G) & 3
        if k < LZ*W: r = (k % W, k//W, q)
        elif k-LZ*W < 512*(W-512): k -= LZ*W; a2 = k % (W-512); r = (a2 + (512 if a2 >= LX else 0), LZ + k//(W-512), q)
        else: k -= LZ*W + 512*(W-512); r = (k % W, LZ+512+k//W, q)
    return 0 <= code < 1 << 24 and (5120+4*r[0], 4*r[1], r[2]) == (x, z, d)

def run():
    import os; cwd = os.getcwd(); os.chdir(ROOT); g = {}
    try: exec(compile(SRC, 'audit.py', 'exec'), g)
    finally: os.chdir(cwd)
    v, valid, water, foot, sea, shift, wl, light, walk, NAMES = (g[k] for k in ('v','valid','water','foot','sea','shift','wl','light','walk','NAMES')); xx = g['xx'] + 0*g['zz']; zz = g['zz'] + 0*g['xx']
    window = (xx >= 5160) & (xx < 14296) & (zz >= 40) & (zz < 7128) & ~((xx >= 7792) & (xx <= 8016) & (zz >= 3816) & (zz <= 4040))
    pads = {}
    for d, (dx, dz) in enumerate(((1,0),(0,1),(-1,0),(0,-1))):                          # water -> land: east, south, west, north
        ok = sea & window & shift(foot, dz*6, dx*6) & shift(foot, dz*8, dx*8)
        for side in (-1, 0, 1):
            seen = np.zeros_like(ok)
            for i in range(7):
                oy, ox = dz*i+side*dx, dx*i-side*dz; sand = shift(valid & (v == 5), oy, ox); ok &= sand | (~seen & shift(water, oy, ox)); seen |= sand
            ok &= sand
        for y, x in zip(*np.nonzero(ok)): pads.setdefault((int(x+dx*6), int(y+dz*6)), []).append((int(5120+4*x), int(4*y), d))
    sizes = np.bincount(wl.ravel()); out = {}
    for n in LANDS:
        i = NAMES.index(n); m = (light == i) & walk; ids = np.bincount(wl[m]); ids[0] = 0; main = int(ids.argmax())
        mine = {p: q for p, q in pads.items() if light[p[1], p[0]] == i}; on = {p: q for p, q in mine.items() if wl[p[1], p[0]] == main}
        bad = [q for r in mine.values() for q in r if not codec(*q)]
        best = None
        if on:                                                                               # the widest beach: most neighbouring pads
            P = set(on); best = max(sorted(P), key=lambda p: sum((p[0]+a, p[1]+b) in P for a in range(-8, 9) for b in range(-8, 9)))
        out[n] = dict(main_land_cells=int(ids[main]), share_of_walkable=round(float(ids[main]/max(1, m.sum())), 2), landing_pads=len(mine), pads_on_main_land=len(on),
                      other_islands_with_pads=len({int(wl[p[1], p[0]]) for p in mine} - {main}), codec_failures=len(bad),
                      best=None if not best else dict(ship=on[best][0][:2], ashore=(5120+4*best[0], 4*best[1]), facing=('east','south','west','north')[on[best][0][2]]))
    return out, g, pads

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--json'); a = ap.parse_args(); out, g, pads = run()
    for n, r in out.items(): print(f'{n:17} main land {r["main_land_cells"]:7} ({r["share_of_walkable"]:.0%})  pads {r["landing_pads"]:4}  on main {r["pads_on_main_land"]:4}  other islands {r["other_islands_with_pads"]:3}  codec bad {r["codec_failures"]}  best {r["best"]}')
    if a.json: Path(a.json).write_text(json.dumps(out, indent=1))
    sys.exit(any(not r['pads_on_main_land'] or r['codec_failures'] for r in out.values()))
