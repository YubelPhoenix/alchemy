"""Editor preview of a generated canvas effect: the same particle maths as
battle_anim/canvas_fx.c, drawn over a plain field with stand-in targets.
Labelled EDITOR PREVIEW on every frame; it is never native evidence."""
from PIL import Image, ImageDraw

TARGETS = [(30, 96), (44, 92)]  # texels: canvas x is half the screen x


def sin64(step):
    q = [0, 25, 50, 74, 98, 121, 142, 162, 181, 198, 213, 226, 237, 245, 251, 255, 256]
    step &= 63
    if step < 16: return q[step]
    if step < 32: return q[32 - step]
    if step < 48: return -q[step - 32]
    return -q[64 - step]


def ramp(fx):
    pal = [(0, 0, 0)]
    for level in range(1, 64):
        c = [fx['low'][k] + (fx['high'][k] - fx['low'][k]) * level // 44 if level <= 44
             else fx['high'][k] + (31 - fx['high'][k]) * (level - 44) // 19 for k in range(3)]
        pal.append(tuple(v * 255 // 31 for v in c))
    return pal


def glow(size, peak):
    r2 = size * size
    return [[0 if ((x * 2 - size + 1) ** 2 + (y * 2 - size + 1) ** 2) >= r2 else
             peak - peak * ((x * 2 - size + 1) ** 2 + (y * 2 - size + 1) ** 2) // (r2 + 1)
             for x in range(size)] for y in range(size)]


def render(fx, out):
    pal = ramp(fx)
    cx = sum(t[0] for t in TARGETS) // len(TARGETS); cy = sum(t[1] for t in TARGETS) // len(TARGETS)
    glows = [(glow(e['sizeYoung'], e['peak'] * 3 // 4), glow(e['sizeOld'], e['peak'])) for e in fx['emitters']]
    seed, parts, frames = fx['seed'], [], []
    canvas = [[0] * 120 for _ in range(160)]
    for tick in range(fx['frames'] + fx['fade']):
        canvas = [[v * 3 // 4 for v in row] for row in canvas]  # the canvas fades each frame
        if tick < fx['frames']:
            for ei, e in enumerate(fx['emitters']):
                if not e['spawnStart'] <= tick < e['spawnEnd']: continue
                for _ in range(e['perFrame']):
                    if len(parts) >= 48: break
                    seed = (seed * 1103515245 + 12345) & 0xffffffff
                    tgt = (seed >> 16) % len(TARGETS)
                    a = ('each_target', 'centre', 'left', 'right')[e['anchor']]
                    x, y = {'each_target': TARGETS[tgt], 'centre': (cx, cy),
                            'left': (cx - e['offsetX'], cy), 'right': (cx + e['offsetX'], cy)}[a]
                    if a not in ('left', 'right'): x += e['offsetX']
                    parts.append([ei, x, y + e['offsetY'], (seed >> 8) & 0xff, 1])
            alive = []
            for p in parts:
                ei, x0, y0, r, t = p; e = fx['emitters'][ei]; p[4] += 1
                if t > e['life']: continue
                alive.append(p)
                path = ('spiral', 'converge', 'sweep', 'burst', 'fall')[e['path']]
                if path == 'spiral':
                    rad = e['radius'] - e['radius'] * t * 3 // (e['life'] * 4)
                    x, y = x0 + rad * sin64(r + t * e['spin']) // 256, y0 - t * e['speed'] // 4
                elif path == 'converge':
                    lean = 0 if tick < e['leanStart'] else 64 if tick >= e['leanEnd'] else (tick - e['leanStart']) * 64 // (e['leanEnd'] - e['leanStart'] + 1)
                    x, y = x0 + (cx - x0) * lean * t // (64 * e['life']) + (r & 7) - 4, y0 - t * e['speed'] // 4
                elif path == 'sweep':
                    x = x0 - e['radius'] + t * e['speed'] // 4
                    y = y0 + ((r & 31) - 16) * e['radius'] // 32 + (2 if (t // 12) & 1 else -2)
                elif path == 'burst':
                    x, y = x0 + sin64(r) * t * e['speed'] // 1024, y0 + sin64(r + 16) * t * e['speed'] // 1024
                else:
                    x, y = x0 + ((r & 31) - 16) * e['radius'] // 32, y0 - e['radius'] * 2 + t * e['speed'] // 4
                g = glows[ei][t * 2 >= e['life']]; s = len(g)
                for gy in range(s):
                    for gx in range(s):
                        px, py = x - s // 2 + gx, y - s // 2 + gy
                        if 0 <= px < 120 and 0 <= py < 160 and g[gy][gx]:
                            canvas[py][px] = min(63, canvas[py][px] + g[gy][gx])
            parts = alive
        im = Image.new('RGB', (240, 160), (40, 70, 40)); d = ImageDraw.Draw(im)
        for tx, ty in TARGETS: d.rectangle([tx * 2 - 8, ty - 24, tx * 2 + 8, ty], outline=(200, 200, 200))
        hit = tick in [h for h in fx['hits'] if h]
        px = im.load()
        for y in range(160):
            for x in range(120):
                v = canvas[y][x]
                if v:
                    c = pal[v]
                    for k in (0, 1):
                        b = px[x * 2 + k, y]; px[x * 2 + k, y] = tuple(min(255, b[i] + c[i]) for i in range(3))
        d.text((2, 2), 'EDITOR PREVIEW - not native', fill=(255, 255, 0))
        if hit: d.text((2, 148), 'hit', fill=(255, 255, 255))
        frames.append(im)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=33, loop=0)
