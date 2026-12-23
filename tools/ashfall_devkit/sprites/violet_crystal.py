"""The violet crystal: the crack in the Tunnel Ruins (spr_137, five frames) and the shard in three graveyards, larger each time (spr_138-140).
Drawn by hand in the signpost's palette. Crack animations: 1 hairline, 2 it splits, 3 open and breathing, 4 a lamp on the floor."""
from pathlib import Path
from PIL import Image
S = Path(__file__).resolve().parents[3]/'games/tbs/src/graphics/sprite'
d = Image.open(S/'spr_274.png'); p = d.getpalette()[:672]
near = lambda c: min(range(1, 224), key=lambda i: sum((a-b)**2 for a, b in zip(p[3*i:3*i+3], c)))
C = {k: near(v) for k, v in {'k': (16, 0, 32), 'd': (64, 0, 104), 'v': (120, 40, 184), 'l': (184, 104, 240), 'w': (248, 224, 248), 'g': (56, 72, 56),
                             'o': (56, 32, 0), 'b': (176, 112, 40), 'y': (248, 216, 88)}.items()}
def save(n, frames, size, anims):
    im = Image.new('P', (size[0], size[1]*len(frames))); im.putpalette(d.getpalette()); im.putdata([v for f in frames for r in f for v in r])
    im.save(S/('spr_%03d.png' % n), transparency=0); (S/('spr_%03d.tsv' % n)).write_text(''.join('anim\t%s\n' % a for a in anims))
# One crooked line down the wall: (row, middle, half width when open)
FULL = list(zip(
    [17, 17, 16, 16, 15, 15, 15, 16, 16, 17, 17, 18, 18, 18, 17, 17, 16, 15, 15, 14, 14, 14, 15, 15, 16, 16, 17, 17, 17, 16, 16, 16, 15, 15, 15, 15, 16, 16, 16, 16, 16, 16],
    [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7]))
PATH = [(16+i,)+FULL[i*42//30] for i in range(30)]          # the wall is 32 pixels high
def crack(k, glow):
    f = [[0]*32 for _ in range(48)]
    for y, x, h in PATH:
        w = round(h*k)
        if w == 0: f[y][x] = C['v']; f[y][x+1] = C['d']; continue
        for i in range(-w-1, w+2):
            e = w-abs(i)
            f[y][x+i] = C['g'] if e < 0 else C['w' if glow == 2 and y % 3 else 'l'] if e == 0 else C['l' if glow == 1 else 'v'] if e == 1 else C['v' if glow == 2 else 'd'] if e == 2 else C['k']
    if k > .5:                                                            # crystal teeth at the foot and along one side
        for y, x, s in ((44, 10, 5), (45, 22, 4), (36, 9, 3), (31, 23, 3)):
            for j in range(s):
                for i in range(-(s-j)//2, (s-j)//2+1): f[y-j][x+i] = C['w' if i == 0 and j else 'l' if i < 0 else 'v']
    return f
LAMP = """
...oo...
..o..o..
.oobboo.
.oyyyyo.
.oywwyo.
.oywwyo.
.oyyyyo.
.obbbbo.
oobbbboo
"""
def lamp():
    f = [[0]*32 for _ in range(48)]
    for j, r in enumerate(LAMP.strip().split('\n')):
        for i, c in enumerate(r):
            if c != '.': f[37+j][12+i] = C[c]
    return f
# The hardware draws 32x64 and not 32x48: the drawing stands at the foot of the taller frame.
TALL = lambda f: [[0]*32 for _ in range(16)]+f
save(137, [TALL(f) for f in (crack(0, 0), crack(.45, 1), crack(1, 0), crack(1, 1), crack(1, 2), lamp())], (32, 64),
     ['frame 0 6, hold', 'frame 0 6, hold', 'frame 0 6, frame 1 10, frame 4 6, frame 2 6, hold', 'frame 2 22, frame 3 16, frame 4 10, frame 3 16, loop', 'frame 5 6, hold'])
def shard(spikes, glow):
    f = [[0]*32 for _ in range(32)]
    for x, h, w, lean in spikes:
        for j in range(h):
            r = min(w, (h-j)*w//(h//2+1)+(j < h-1)); c = x+lean*j//h
            for i in range(-r, r+1):
                k = 'k' if abs(i) == r else 'w' if i == -r+1 and (glow or j % 4) else 'l' if i < 0 else 'v' if i <= r//2 else 'd'
                if 0 <= c+i < 32: f[27-j][c+i] = C[k]
        if x+lean < 32: f[27-h][x+lean] = C['k']
    return f
for n, sp in ((138, [(14, 8, 2, 1), (18, 5, 2, 2)]), (139, [(12, 9, 2, -2), (16, 15, 3, 1), (20, 8, 2, 3)]), (140, [(10, 13, 3, -3), (16, 25, 4, 1), (22, 16, 3, 4), (6, 7, 2, -2)])):
    save(n, [shard(sp, 0), shard(sp, 1)], (32, 32), ['frame 0 6, hold', 'frame 0 40, frame 1 14, loop'])
