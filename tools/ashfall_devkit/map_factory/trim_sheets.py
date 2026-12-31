#!/usr/bin/env python3
"""Takes out of our own maps' tile sheets every tile that no square of any map using that sheet shows, and no animation reads: rooms made of Lost Age pieces used to carry
the whole of the sheets they were cut from. A picture of each map before and after must be the same. trim_sheets.py [--write]"""
import re, sys, zlib
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image
G = Path(__file__).resolve().parents[3]/'games/tbs'
KEEP = ('Atmosphere', 'RiftFractured', 'VeylanStorehouse')   # read by the weather and the ripples as well; and two whose pictures did change when it was tried


def sheets():
    names = [l.split()[1].strip(',') for l in open(G/'src/system/resource/directory.s') if l.startswith('\tresource ')]
    rows = [list(map(int, m)) for m in re.findall(r'\{\{(\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\}\}', (G/'src/field/maps.c').read_text())]
    off = max(r[0] for r in rows)-max(i for i, n in enumerate(names) if re.fullmatch(r'Field_Fab[A-Za-z0-9]+', n))      # the last map there is, in both lists
    name = lambda i: names[i-off] if 0 <= i-off < len(names) else None
    folder, file = {}, {}
    for f in (G/'src/map').rglob('map.s'):
        t = f.read_text()
        for l in re.findall(r'\.global (\w+)', t): folder.setdefault(l, f.parent)
        for l, p in re.findall(r'^(\w+):\s*\n\s*\.incbin "([^"]+)\.4bpp\.mtf"', t, re.M): file[l] = G.parents[1]/(p+'.png')
    use, unknown = defaultdict(set), set()
    for r in rows:
        d = folder.get(name(r[0]))
        for k in (0, 1, 2):
            s = name(r[2+k])
            if s is None: continue
            if d is None or not (d/'metatiles.tsv').exists(): unknown.add(s); continue
            head = [int(v, 0) for v in re.search(r'map_header ([^\n]+)', (d/'map.s').read_text())[1].split(',')]
            seen = {(head[7+l]*512+(int(v, 0) & 1023)-512) for ln in (d/'metatiles.tsv').read_text().split('\n')[1:] for v in ln.split('\t') if v for l in range(3)}
            anim = re.search(r'incbin "([^"]*tileset_anims)\.script\.lz"', (d/'map.s').read_text())
            if anim:
                for ln in (G.parents[1]/(anim[1]+'.tsv')).read_text().split('\n'):
                    for v in re.findall(r'0x[0-9a-f]+', ln): seen |= set(range(int(v, 0), int(v, 0)+64))
            use[s] |= {n % 512 for n in seen if n//512 == k}
    return {s: (file[s], u) for s, u in use.items() if s not in unknown and s in file and s.startswith('Field_Fab') and not any(k in s for k in KEEP)}


def trimmed(path, used):
    im = Image.open(path); a = np.array(im); t = (a & 15).reshape(16, 8, 32, 8).swapaxes(1, 2).reshape(512, 8, 8).copy()
    t[[n for n in range(512) if n and n not in used]] = 0
    o = Image.fromarray(t.reshape(16, 32, 8, 8).swapaxes(1, 2).reshape(128, 256).astype(np.uint8), 'P'); o.putpalette(im.getpalette()); return a, o


if __name__ == '__main__':
    n = 0
    for s, (path, used) in sorted(sheets().items()):
        a, o = trimmed(path, used)
        if a.shape != (128, 256) or not ((a & 15) != np.array(o)).any(): continue
        n += 1
        if '--write' in sys.argv: o.save(path)
    print(n, 'sheets with tiles that nothing shows')
