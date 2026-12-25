#!/usr/bin/env python3
"""What did a change of art change? Draws every map, both worlds and every other picture, as they were and as they are, and shows each one that differs.
(The author, 24 December 2026, of blocks of sea on Weyard's mountains: a tile drawn for Nereth was one that Weyard also used. Nobody had looked at everything that uses a picture before changing it.)
    beforeafter.py [REF] [--out DIR] [--mean NAME ...]     REF is what to compare with, HEAD by default
--mean names what was meant to change (part of a map's or picture's name); anything else that changed makes it exit 1. With --out every change is saved as a picture: before, after, and where."""
import hashlib, subprocess, sys, tempfile, pickle
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; KEEP = ROOT/'tools/out/beforeafter'
def world(root, name, day=False):
    """a world map drawn flat, at its own colours: blocks of 16 by 16 squares, 16 by 20 of them for Weyard and 18 by 14 for Nereth"""
    s = root/'games/tbs/src'; art = s/'graphics/world_map'; low = name == 'lower_world'
    sheets = ('a', 'b', *(('lower_c', 'lower_d') if low and (art/'tiles_lower_c.png').is_file() else ('c', 'd')))
    t = np.concatenate([np.array(Image.open(art/f'tiles_{n}.png')).reshape(8, 8, 16, 8).swapaxes(1, 2).reshape(128, 8, 8) for n in sheets])
    p = art/('palette_lower.png' if low and not day else 'palette_a.png'); pal = np.array(Image.open(p).convert('RGB')).reshape(-1, 3)[:256]; pal = np.vstack([pal, np.zeros((256-len(pal), 3), int)]).astype(np.uint8)
    rows = [l.split('\t') for l in (s/'map/default/metatiles.tsv').read_text().splitlines()[1:]]; mt = np.array([[int(v, 16) for v in r] for r in rows])
    b = np.array([[0 if v == '-' else int(v, 16) & 0xffff for v in r.split()] for r in (s/f'map/{name}/blocks.tsv').read_text().splitlines() if r]); n = b.shape[0]//16; g = b.reshape(n, 16, 32, 16).swapaxes(1, 2).reshape(-1, 16, 16)
    out = None; X, Z = (18, 14) if low else (16, 20); T = X*Z
    for l in (0, 1):
        c = g[l*T:l*T+T].reshape(Z, X, 16, 16).swapaxes(1, 2).reshape(Z*16, X*16); c = np.minimum(c, len(mt)-1); q = mt[c]+0
        pix = np.empty((c.shape[0]*16, c.shape[1]*16), np.uint8)
        for k, (y, x) in enumerate(((0, 0), (0, 8), (8, 0), (8, 8))):
            tt = t[l*256+q[..., k].clip(0, 255)]
            for i in range(8): pix[y+i::16, :].reshape(c.shape[0], c.shape[1], 16)[..., x:x+8] = tt[:, :, i]
        rgb = pal[pix]; out = rgb if out is None else np.where((pix > 0)[..., None], rgb, out)
    return out
def draw(root):
    """every map as a picture, by name"""
    code = 'import sys,pickle; sys.path.insert(0,"tools/qa"); from seamcheck import *\nP=viewer.Project(str(ROOT)); o={}\nfor w in (True,False):\n  for n,d in maps(P,w): o[n]=ground(P,d)[0]\npickle.dump(o,open(sys.argv[1],"wb"))'
    with tempfile.NamedTemporaryFile(suffix='.pk') as f: subprocess.run([sys.executable, '-c', code, f.name], cwd=root, check=True); out = pickle.load(open(f.name, 'rb'))
    for n in ('world', 'lower_world'):
        try: out['the map of '+('Weyard' if n == 'world' else 'Nereth')] = world(root, n)
        except FileNotFoundError: pass
    return out
def before(ref):
    h = subprocess.run(['git', 'rev-parse', ref], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip(); f = KEEP/f'{h}.pk'
    if f.is_file(): return pickle.load(open(f, 'rb')), h
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(f'git archive {h} games/tbs/src games/tbs/include tools/qa | tar -x -C {t}', shell=True, cwd=ROOT, check=True)
        for p in (ROOT/'tools/qa').rglob('*.py'): (Path(t)/p.relative_to(ROOT)).parent.mkdir(parents=True, exist_ok=True); (Path(t)/p.relative_to(ROOT)).write_bytes(p.read_bytes())
        o = draw(Path(t))
    KEEP.mkdir(parents=True, exist_ok=True); [p.unlink() for p in sorted(KEEP.glob('*.pk'), key=lambda p: p.stat().st_mtime)[:-2]]; pickle.dump(o, open(f, 'wb')); return o, h
def compare(a, b):
    """[(name, share of the picture, box in pixels)] for what differs"""
    out = []
    for n in sorted(set(a) | set(b)):
        if n not in a: out.append((n, 'new', None)); continue
        if n not in b: out.append((n, 'gone', None)); continue
        if a[n].shape != b[n].shape: out.append((n, 'another size', None)); continue
        d = (a[n] != b[n]).any(-1)
        if d.any(): z, x = np.nonzero(d); out.append((n, f'{100*d.mean():.1f}% of it' if d.mean() > .001 else f'{int(d.sum())} dots', tuple(int(v) for v in (x.min(), z.min(), x.max()+1, z.max()+1))))
    return out
def pictures(ref):
    """every other changed picture: people, enemies, icons, battle grounds"""
    r = subprocess.run(['git', 'diff', '--name-only', ref, '--', 'games/tbs/src/graphics'], cwd=ROOT, capture_output=True, text=True).stdout.split(); return [p for p in r if p.endswith('.png') and '/world_map/' not in p]
def save(out, n, a, b, box):
    if box is None: return
    x0, z0, x1, z1 = (max(0, box[0]-48), max(0, box[1]-48), box[2]+48, box[3]+48); q = [Image.fromarray(i[z0:z1, x0:x1]) for i in (a, b)]; d = (a != b).any(-1)[z0:z1, x0:x1]
    m = np.array(q[1])//3; m[d] = (255, 60, 60); q.append(Image.fromarray(m)); w, h = q[0].size; c = Image.new('RGB', (w*3+16, h)); [c.paste(i, (k*(w+8), 0)) for k, i in enumerate(q)]; c.save(out/(n.replace(' ', '_')+'.png'))
def main(a):
    out = None; mean = []
    if '--out' in a: i = a.index('--out'); out = Path(a[i+1]); out.mkdir(parents=True, exist_ok=True); del a[i:i+2]
    if '--mean' in a: i = a.index('--mean'); mean = a[i+1:]; del a[i:]
    ref = a[0] if a else 'HEAD'; old, h = before(ref); new = draw(ROOT); ch = compare(old, new); pics = pictures(ref); stray = 0
    for n, how, box in ch:
        ok = any(m.lower() in n.lower() for m in mean); stray += not ok; print(f'{"meant  " if ok else "LOOK AT"} {n:44s} {how}'+(f'  squares {box[0]//16},{box[1]//16} to {box[2]//16},{box[3]//16}' if box else ''))
        if out: save(out, n, old.get(n), new.get(n), box)
    for p in pics: ok = any(m.lower() in p.lower() for m in mean); stray += not ok; print(f'{"meant  " if ok else "LOOK AT"} {p}')
    if not ch and not pics: print('nothing looks different')
    return bool(stray)
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
