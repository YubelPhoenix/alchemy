"""The shapes of Ashfall's own weapons, so that none of them passes for a famous one: the author's models bent and joined into something else.
The Ferryman's Mace, a cage for a lamp on a boat's pole; the Weigher's Axe, a hooked blade with a scale's pan for its counterweight; the Moon Sword, a half moon."""
from hold import *


def outward(ps, bodies, idle=((0, 2, 4), (1, 3, 5)), tilt=16):
    """The sharp side (-x of the model) turned away from the holder's head in every pose, the broad side to us; steady while they only breathe."""
    ps = [list(p) for p in ps]
    for p, B in zip(ps, bodies):
        z, x = np.nonzero(B > 0)
        if not len(z): continue
        t = z < z.min()+13; head = np.array([x[t].mean(), z[t].mean()]); q = pose(np.array([[0, 0, 0], [0, 6., 0]]), p); a = q[1, :2]*[1, -1]; u = (q[1]-q[0])[:2]*[1, -1]; n = np.array([-u[1], u[0]]); n = n if n@(a-head) > 0 else -n
        def out(r): w = pose(np.array([[0, 0, 0], [-1., 0, 0]]), [0, 0, p[2], p[3], r, 1]); return ((w[1]-w[0])[:2]*[1, -1])@n
        p[4] = max(range(0, 360, 3), key=out)+tilt
    for g in idle:
        for i in g[1:]: ps[i][2:5] = ps[g[0]][2:5]
    return [tuple(p) for p in ps]


def inside(P, ps, idle=((0, 2, 4), (1, 3, 5))):
    """A pose whose blade would be cut by the edge of the 64x64 picture is turned in the hand, as little as will do."""
    V = P.reshape(-1, 3); ps = [list(p) for p in ps]
    def cut(p): q = pose(V, p); x, y = q[:, 0], -q[:, 1]; return max(0, 1.2-x.min())+max(0, x.max()-62.8)+max(0, 1.2-y.min())+max(0, y.max()-62.8)
    for p in ps:
        if cut(p) > .1: a = p[2]; p[2] = min((a+d for d in range(-8, 9, 2)), key=lambda t: cut([*p[:2], t, *p[3:]])*8+abs(t-a)*.25)
    for g in idle:
        for i in g[1:]: ps[i][2] = ps[g[0]][2]
    return [tuple(p) for p in ps]


def solid(tex):
    """a texture point that is not see-through, for things of one colour"""
    a = np.asarray(tex)[..., 3] > 0; h, w = a.shape; z, x = min(np.argwhere(a[1:-1, 1:-1] & a[2:, 1:-1] & a[:-2, 1:-1] & a[1:-1, 2:] & a[1:-1, :-2])+1, key=lambda q: abs(q[0]-h/2)+abs(q[1]-w/2)); return (x+.5)/w, 1-(z+.5)/h


def split(P, T, tex, parts):
    """An atlas with the picture once for each part, in its own colours: parts are (which triangles, colour change)."""
    n = len(parts); A = Image.new('RGBA', (tex.width*n, tex.height)); T = T.copy(); T[..., 0] = np.mod(T[..., 0], 1.000001)*.998/n
    for i, (m, f) in enumerate(parts): A.paste(recolour(tex, f), (tex.width*i, 0)); T[m, :, 0] += i/n
    return T, A


def finer(P, T, n=3):
    """every triangle into four, n times, so that a flat piece can bend"""
    for _ in range(n):
        q = []; u = []
        for X, o in ((P, q), (T, u)):
            a, b, c = X[:, 0], X[:, 1], X[:, 2]; ab, bc, ca = (a+b)/2, (b+c)/2, (c+a)/2; o += [np.stack(t, 1) for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))]
        P, T = np.concatenate(q), np.concatenate(u)
    return P, T


def ball(at, r, uv, k=10):
    """a round thing of one colour: the texture point `uv`"""
    q = []; f = lambda i, j: np.array(at)+r*np.array([np.sin(np.pi*i/k)*np.cos(2*np.pi*j/k), np.cos(np.pi*i/k), np.sin(np.pi*i/k)*np.sin(2*np.pi*j/k)])
    for i in range(k):
        for j in range(k): a, b, c, d = f(i, j), f(i+1, j), f(i+1, j+1), f(i, j+1); q += [[a, b, c], [a, c, d]]
    P = np.array(q, float); return P, np.tile(np.array(uv, float), (len(P), 3, 1))


def water(h, s, v): return (.45-.05*v, min(1, s*.95)*(.8-.5*max(0, v-.6)), min(1, .12+v*1.0)) if .55 < h < .95 else (h, s, v)
def wood(h, s, v): return (.07, .45, .14+v*.42) if h < .06 or h > .94 else (.55, .10, min(1, .16+v*.95))
def lamp(h, s, v): return (.16, .38, 1.)
def ferryman(dae, png):
    P, T = load(dae); P = turn(P, -90, 0, 0); tex = Image.open(png).convert('RGBA'); haft = abs(P[..., 0]).max(1) < .4
    H, U = finer(P[~haft], T[~haft]); y0, y1 = H[..., 1].min(), H[..., 1].max(); t = (H[..., 1]-y0)/(y1-y0); w = 1.5*np.clip(1-t**3.2*.93, 0, 1); H[..., 0] *= w; H[..., 2] *= w           # the horns meet over the lamp
    B, V = ball((0, y0+(y1-y0)*.46, 0), .46, solid(tex)); n = [haft.sum(), len(H), len(B)]; P, T = np.concatenate([P[haft]*[1.3, 1, 1.3], H, B]), np.concatenate([T[haft], U, V])
    k = np.repeat(np.arange(3), n); T, A = split(P, T, tex, [(k == 0, wood), (k == 1, water), (k == 2, lamp)]); P = P*[1.1, 1.25, 1.1]; P[..., 1] -= 1.; return P, T, A


def salt(h, s, v): return (.12, .08, min(1, .5+v*.6)) if v > .5 else (.61, .5, .13+v*.9)
def brass(h, s, v): return (.115, .72-.4*max(0, v-.5), min(1, .22+v*.95))
def weigher(dae, png):
    P, T = load(dae); P = turn(P, -90, 0, 0); tex = Image.open(png).convert('RGBA'); haft = abs(P[..., 0]).max(1) < .62; back = P[..., 0].min(1) > .1; blade = ~haft & ~back; H, U = finer(P[blade], T[blade], 2)
    y = H[..., 1]; m = 4.6; out = np.clip((-H[..., 0]-.4)/2.3, 0, 1); H[..., 1] = np.where(y < m, m+(y-m)*(1+.75*out), m+(y-m)*(1-.45*out))+.25; H[..., 0] = H[..., 0]*1.1+np.clip((m-y)/2.2, 0, 1)**2*.25*out                     # a long hook below, little above
    B, V = ball((1.35, 4.75, 0), .78, solid(tex)); n = [haft.sum(), len(H), len(B)]; P, T = np.concatenate([P[haft], H, B]), np.concatenate([T[haft], U, V]); k = np.repeat(np.arange(3), n)
    T, A = split(P, T, tex, [(k == 0, brass), (k == 1, salt), (k == 2, lambda h, s, v: (.115, .62, .78))]); return P, T, A


def moon(dae, png):
    P, T = load(dae); P = turn(P, -90, 0, 0); tex = Image.open(png).convert('RGBA'); hilt = P[..., 1].max(1) < 2.6; y0, y1, N, M = .9, 10.1, 28, 6; q, u = [], []
    def at(i, j, side):                                                                  # a half moon: the back straight, the edge one long curve that ends in a point above it
        s, k = i/N*2-1, j/M; out = .55-2.75*np.sqrt(np.clip(1-abs(s)**2.3, 0, 1)); inn = .62-.10*(1-s**2); return [out+(inn-out)*k, y0+(y1-y0)*i/N, side*.3*(1-(2*k-1)**2)*np.sqrt(1-s**2)], [.455-.30*k, 1-(.36+.56*(1-i/N))]
    for side in (1, -1):
        for i in range(N):
            for j in range(M):
                c = [at(i, j, side), at(i+1, j, side), at(i+1, j+1, side), at(i, j+1, side)]
                for t in ((0, 1, 2), (0, 2, 3)): q.append([c[n][0] for n in t]); u.append([c[n][1] for n in t])
    k = np.repeat(np.arange(2), [hilt.sum(), len(q)]); P, T = np.concatenate([P[hilt], q]), np.concatenate([T[hilt], u])
    T, A = split(P, T, tex, [(k == 0, lambda h, s, v: (.62, .20, min(1, .22+v*.95)) if h < .12 or h > .88 else (.70, .5, .16+v*.6)), (k == 1, lambda h, s, v: (.72, .06, 1.) if v > .8 else (.74, .20+.42*(1-v), min(1, .34+v*.85)))]); return P, T, A
