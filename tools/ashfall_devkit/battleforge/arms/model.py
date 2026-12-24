#!/usr/bin/env python3
"""Pictures of a textured COLLADA model, for a weapon to be painted from. The models themselves are never kept in the repository.
`model.py MODEL.dae TEXTURE.png OUT.png [size] [turn]`; `load`, `render` for other tools."""
import sys
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
def load(path):
    r = ET.parse(path).getroot(); q = lambda e, p: e.findall('/'.join('{*}'+x for x in p.split('/')))
    tris = []
    for m in r.iterfind('.//{*}mesh'):
        src = {}
        for s in q(m, 'source'):
            f = s.find('{*}float_array'); a = s.find('.//{*}accessor'); n = int(a.get('stride', 1)); src['#'+s.get('id')] = np.array((f.text or '').split(), float).reshape(-1, n) if f is not None and f.text else None
        shared = {}
        for v in q(m, 'vertices'):
            for i in v.findall('{*}input'):
                if i.get('semantic') == 'POSITION': src['#'+v.get('id')] = src[i.get('source')]
                if i.get('semantic') == 'TEXCOORD': shared['TEXCOORD'] = i.get('source')
        for tag in ('triangles', 'polylist', 'polygons'):
            for t in m.findall('{*}'+tag):
                ins = {i.get('semantic'): (int(i.get('offset')), i.get('source')) for i in reversed(t.findall('{*}input'))}; st = 1+max(int(i.get('offset')) for i in t.findall('{*}input'))
                ins.update({k: (ins['VERTEX'][0], v) for k, v in shared.items() if k not in ins})
                ps = [np.array(p.text.split(), int).reshape(-1, st) for p in t.findall('{*}p')]
                if tag == 'polylist':
                    c = np.array(t.find('{*}vcount').text.split(), int); ps = np.split(ps[0], np.cumsum(c)[:-1])
                elif tag == 'triangles': ps = np.split(ps[0], len(ps[0])//3)
                for p in ps:
                    P = src[ins['VERTEX'][1]][p[:, ins['VERTEX'][0]]][:, :3]; T = src[ins['TEXCOORD'][1]][p[:, ins['TEXCOORD'][0]]][:, :2] if 'TEXCOORD' in ins else np.zeros((len(p), 2))
                    for k in range(1, len(p)-1): tris.append((P[[0, k, k+1]], T[[0, k, k+1]]))
    return np.array([t[0] for t in tris]), np.array([t[1] for t in tris])
def turn(P, x, y, z):
    for a, (i, j) in ((x, (1, 2)), (y, (2, 0)), (z, (0, 1))):
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); Q = P.copy(); Q[..., i] = P[..., i]*c-P[..., j]*s; Q[..., j] = P[..., i]*s+P[..., j]*c; P = Q
    return P
def render(P, T, tex, size, scale=None, centre=None, light=(-.45, .65, .6), dim=.55):
    """from +z, y up; RGBA"""
    W, H = size; t = np.asarray(tex.convert('RGBA')).astype(float); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)
    centre = (lo+hi)/2 if centre is None else centre; scale = scale or .94*min(W/(hi[0]-lo[0]+1e-9), H/(hi[1]-lo[1]+1e-9))
    S = np.stack([(P[..., 0]-centre[0])*scale+W/2, H/2-(P[..., 1]-centre[1])*scale, P[..., 2]], -1); out = np.zeros((H, W, 4)); zb = np.full((H, W), -1e18); L = np.array(light)/np.linalg.norm(light)
    for p, u, w in zip(S, T, P):
        n = np.cross(w[1]-w[0], w[2]-w[0]); m = np.linalg.norm(n)
        if m < 1e-12: continue
        n = n/m; n = n if n[2] > 0 else -n; sh = dim+(1.15-dim)*max(0, n@L)
        x0, y0 = np.maximum(np.floor(p[:, :2].min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(p[:, :2].max(0)).astype(int)+1, (W, H))
        if x1 <= x0 or y1 <= y0: continue
        Y, X = np.mgrid[y0:y1, x0:x1]+.5; d = (p[1, 1]-p[2, 1])*(p[0, 0]-p[2, 0])+(p[2, 0]-p[1, 0])*(p[0, 1]-p[2, 1])
        if abs(d) < 1e-9: continue
        a = ((p[1, 1]-p[2, 1])*(X-p[2, 0])+(p[2, 0]-p[1, 0])*(Y-p[2, 1]))/d; b = ((p[2, 1]-p[0, 1])*(X-p[2, 0])+(p[0, 0]-p[2, 0])*(Y-p[2, 1]))/d; c = 1-a-b
        z = a*p[0, 2]+b*p[1, 2]+c*p[2, 2]; U = a*u[0, 0]+b*u[1, 0]+c*u[2, 0]; V = 1-(a*u[0, 1]+b*u[1, 1]+c*u[2, 1])
        col = t[(np.floor(V*t.shape[0]).astype(int))%t.shape[0], (np.floor(U*t.shape[1]).astype(int))%t.shape[1]]
        on = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6) & (z > zb[y0:y1, x0:x1]) & (col[..., 3] > 127)
        zb[y0:y1, x0:x1][on] = z[on]; o = out[y0:y1, x0:x1]; o[on] = np.concatenate([np.clip(col[on][:, :3]*sh, 0, 255), np.full((on.sum(), 1), 255)], 1)
    return Image.fromarray(out.astype('uint8'))
if __name__ == '__main__':
    P, T = load(sys.argv[1]); n = int((sys.argv+['400']*9)[4]) if len(sys.argv) > 4 else 400; render(turn(P, *map(float, (sys.argv[5] if len(sys.argv) > 5 else '0,0,0').split(','))), T, Image.open(sys.argv[2]), (n, n)).save(sys.argv[3])
