"""Each land's own colours under Nereth's sunless light (sLights in lower_world_light.inc), hues from the design map.
No sun reaches this world: every colour keeps the stock tile's shading, takes the land's hue, and is held to the land's dimness.
Usage: nereth_light.py [--install] [--png DIR]"""
import argparse, colorsys, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/runner')]
from naval_continents import ART
INC = ROOT/'games/tbs/src/scene/lower_world_light.inc'
LANDS = ('Sunless Sea', 'Varethia', 'Namaris', 'Drowned Reach', 'Hollow Lands', 'Obsidian Expanse', 'Zealandia')
WOOD = {16, 25, 38, 60, 74, 78, 182, 33, 50}
def kinds(pal):
    out = []
    for i, (r, g, b) in enumerate(pal):
        h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255); h *= 360
        if i in (1, 2, 3, 6): k = 'deep'
        elif i in (150, 156, 158): k = 'snow'
        elif i in WOOD: k = 'wood'
        elif 190 <= h <= 235 and s > .62: k = 'sea'
        elif 160 <= h < 200 and s > .6: k = 'sea'
        elif 38 <= h <= 62 and s > .2 and v > .8: k = 'sand'
        elif 62 < h < 165 and s > .3: k = 'grass'
        else: k = 'rock'
        out.append(k)
    return out
#            hue taken from the map        dim: how much of the map's brightness survives without a sun
WANT = {
 'Varethia': dict(grass=(82, 108, 104), wood=(38, 58, 76), rock=(98, 92, 126), sand=(150, 142, 156), snow=(160, 160, 190), dim=.8),      # farmland by moonlight
 'Namaris': dict(grass=(100, 108, 158), wood=(86, 52, 150), rock=(140, 126, 178), sand=(196, 188, 214), snow=(176, 244, 252), dim=.88),
 'Drowned Reach': dict(grass=(104, 160, 138), wood=(34, 100, 86), rock=(138, 148, 152), sand=(204, 194, 150), dim=.7),
 'Hollow Lands': dict(grass=(132, 138, 82), wood=(62, 84, 46), rock=(120, 108, 98), sand=(196, 178, 126), dim=.66),
 'Obsidian Expanse': dict(grass=(68, 60, 70), wood=(44, 38, 46), rock=(58, 53, 64), sand=(112, 101, 108), snow=(120, 110, 118), dim=.95),
 'Zealandia': dict(grass=(104, 156, 104), wood=(36, 96, 66), rock=(132, 128, 118), sand=(206, 194, 146), dim=.64)}
SEA = {'Sunless Sea': (1, 1, 1), 'Varethia': (1.02, .98, 1.02), 'Namaris': (1.08, .94, 1.1), 'Drowned Reach': (.98, 1.08, 1.06), 'Hollow Lands': (.95, .95, .82), 'Obsidian Expanse': (1.15, .85, .85), 'Zealandia': (1, 1.02, 1.03)}
GLOW = {('Namaris', 'snow')}                                        # crystal lights itself

def read():
    t = INC.read_text(); a, b = re.search(r'static const u16 sLights\[7\]\[224\] = \{', t).span(); e = t.index('};', b)
    return t, b, e, [[int(v, 0) for v in re.findall(r'0x[0-9a-fA-F]+|\d+', r)] for r in re.findall(r'\{([^{}]+)\}', t[b:e])]
def rgb(c): return np.array([(c & 31), (c >> 5 & 31), (c >> 10 & 31)], float)*255/31
def pack(c): q = np.clip(np.round(np.asarray(c)*31/255), 0, 31).astype(int); return int(q[0] | q[1] << 5 | q[2] << 10)

def make():
    t, b, e, L = read(); pal = np.array(Image.open(ROOT/ART/'palette_a.png').getpalette(), float).reshape(-1, 3)[:224]; K = kinds(pal); lum = pal @ [.3, .59, .11]
    mean = {k: np.mean([lum[i] for i in range(1, 224) if K[i] == k]) for k in set(K)}; new = [list(r) for r in L]
    for n, d in WANT.items():
        i = LANDS.index(n)
        for j in range(1, 224):
            k = K[j]
            if k not in d: continue
            f = lum[j]/mean[k]; f = 1+(f-1)*(.55 if k in ('deep', 'sand') else .95); f *= 1 if (n, k) in GLOW else d['dim']; c = np.array(d[k])*f
            new[i][j] = pack(np.minimum(c, 255))
    # no sun, so no blue: the water is violet-black offshore, a dim purple over the shallows, with a little of the nearest land in it
    at = [55, 70, 100, 125, 150, 185, 215]; ramp = np.array([(17, 11, 36), (24, 16, 48), (42, 29, 78), (60, 43, 104), (80, 60, 130), (112, 92, 162), (150, 134, 192)], float)
    for n, tint in SEA.items():
        i = LANDS.index(n)
        for j in range(1, 224):
            if K[j] == 'sea': new[i][j] = pack(np.array([np.interp(lum[j], at, ramp[:, q]) for q in range(3)])*tint)
            elif K[j] == 'deep' and n == 'Obsidian Expanse': new[i][j] = pack({1: (150, 34, 10), 2: (196, 60, 14), 3: (226, 88, 20), 6: (250, 132, 36)}[j])      # its rivers run with lava
            elif K[j] == 'deep': new[i][j] = pack(np.array([34, 23, 64])*(.8+.4*(lum[j]-45)/25)*tint)                        # rivers and lakes inland
    new[0] = [c if K[j] not in ('sea', 'deep') else new[0][j] for j, c in enumerate(L[0])]                          # the border cliffs stand far from any light: dimmed once (.66, .62, .74), and kept
    import json; C = json.loads(Path(__file__).with_name('nereth_tiles.json').read_text())['colours']
    void = lambda a, b: [a, a, tuple(v*1.12 for v in a), tuple(v*1.25 for v in a), tuple(v*1.4 for v in a)]+b
    own = {'Hollow Lands': void((13, 9, 17), [(38, 32, 30), (62, 54, 47), (88, 78, 67), (118, 108, 84)]), 'Namaris': void((17, 10, 27), [(48, 38, 70), (78, 64, 110), (112, 96, 150), (158, 146, 196)]),
           'Obsidian Expanse': [(128, 26, 10), (196, 54, 12), (238, 96, 20), (255, 146, 40), (255, 212, 96), (24, 20, 26), (52, 40, 44), (92, 60, 52), (150, 84, 52)]}
    for n, cs in own.items():
        for j, c in zip(C, cs): new[LANDS.index(n)][j] = pack(np.minimum(c, 255))
    body = '\n' + ''.join('    {' + ','.join('0x%04x' % v for v in r) + '},\n' for r in new); return t[:b]+body+t[e:], new
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--install', action='store_true'); a = ap.parse_args(); t, new = make(); print([round(float(np.mean([rgb(c).mean() for c in r])), 1) for r in new])
    if a.install: INC.write_text(t)
