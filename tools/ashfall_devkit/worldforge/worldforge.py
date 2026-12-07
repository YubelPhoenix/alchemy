#!/usr/bin/env python3
"""Worldforge: canon-safe world-map landmass candidates for the extended TBS world.

  survey       class map (exterior / Gaia Falls rim / land / reserved / sea), Apojii
  place        validated placement candidates for a landmass (manifest + preview)
  archipelago  split a landmass into islands and place them as a group
  tile         native-terrain preview and quality report for one manifest candidate

Candidates only: nothing here edits games/. GPT decides geography (Namaris, Varethia).
"""
import argparse
import hashlib
import json
import pickle
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import canon
import place as P

PALETTE = np.array([[60, 60, 70], [230, 120, 200], [130, 150, 100], [240, 200, 60],
                    [40, 90, 140], [20, 20, 20]], np.uint8)


def landmass(a):
    if a.image:
        return P.from_image(a.name, a.image)
    return P.from_shape(a.name, a.width, a.height, a.shape)


def model(cache):
    from coast import NativeModel
    p = Path(cache) / 'native-model.pkl'
    if p.exists():
        return pickle.loads(p.read_bytes())
    m = NativeModel(canon.Terrain(canon.ROOT))
    p.write_bytes(pickle.dumps(m))
    return m


def overview(cls, cands, out):
    im = Image.fromarray(PALETTE[cls]).resize((768, 768), Image.Resampling.NEAREST)
    d = ImageDraw.Draw(im)
    for i, c in enumerate(cands):
        x, z = c['x'] / 16, c['z'] / 16
        d.rectangle((x, z, x + c['width'] / 16, z + c['height'] / 16), outline='white')
        d.text((x + 2, z + 2), str(i), fill='white')
    im.save(out)


def manifest(a, cls, info, cands, kind):
    return dict(tool='worldforge', kind=kind, args={k: (str(v) if isinstance(v, Path) else v) for k, v in vars(a).items() if k != 'func'},
                canon_sha256=hashlib.sha256(cls.tobytes()).hexdigest(), apojii=info['apojii'],
                candidates=[{k: v for k, v in c.items() if k != 'landmass'} for c in cands])


def cmd_survey(a, cls, info):
    Image.fromarray(PALETTE[cls]).save(a.out / 'canon-classes.png')
    print(json.dumps(info, indent=1))


def cmd_place(a, cls, info):
    lm = landmass(a)
    cands = [c for sc in a.scales for c in
             P.place(cls, lm, clearance_px=a.clearance, apojii_east=info['apojii']['bbox_px'][2],
                     scales=(sc,), top=a.top)]
    (a.out / 'manifest.json').write_text(json.dumps(manifest(a, cls, info, cands, 'place'), indent=1) + '\n')
    overview(cls, cands, a.out / 'candidates.png')
    for i, c in enumerate(cands):
        np.save(a.out / f'candidate-{i}.npy', np.stack([c['landmass'].land, c['landmass'].mountain, c['landmass'].forest]))
    print(f'{len(cands)} candidates', [(c['x'], c['z'], c['rotation'], c['scale'], c['clearance_px']) for c in cands])


def cmd_archipelago(a, cls, info):
    pieces = P.split(landmass(a), a.pieces, a.channel)
    cands = P.archipelago(cls, pieces, clearance_px=a.clearance, apojii_east=info['apojii']['bbox_px'][2])
    full = int(landmass(a).land.sum()) * 16
    m = manifest(a, cls, info, cands, 'archipelago')
    m['placed_share_of_original'] = round(sum(c['land_px2'] for c in cands) / full, 3)
    (a.out / 'manifest.json').write_text(json.dumps(m, indent=1) + '\n')
    overview(cls, cands, a.out / 'candidates.png')
    for i, c in enumerate(cands):
        np.save(a.out / f'candidate-{i}.npy', np.stack([c['landmass'].land, c['landmass'].mountain, c['landmass'].forest]))
    print(f'{len(cands)}/{a.pieces} islands placed, {m["placed_share_of_original"]:.0%} of the original land')


def cmd_tile(a, cls, info):
    from coast import target_classes, tile, render_words
    from check import terrain, geography, vanilla_baseline
    src = json.loads((a.dir / 'manifest.json').read_text())
    c = src['candidates'][a.index]
    land, mt, fo = np.load(a.dir / f'candidate-{a.index}.npy')
    c['landmass'] = P.Landmass(c['name'], land, mt, fo)
    m = model(a.cache)
    pad = 4 * P.K
    lo, up = tile(m, np.pad(target_classes(c['landmass']), pad), seed=a.seed)
    render_words(canon.Terrain(canon.ROOT), lo, up, scale=2).save(a.dir / f'candidate-{a.index}-terrain.png')
    rep = dict(candidate=a.index, origin_px=[c['x'] - 4 * canon.CELL, c['z'] - 4 * canon.CELL],
               geography=geography(cls, c, info['apojii']['bbox_px'][2], src['args'].get('clearance', 64)),
               terrain=terrain(m, lo, up), vanilla=vanilla_baseline(m, (0, 190, 60, 250)), seed=a.seed)
    np.save(a.dir / f'candidate-{a.index}-words.npy', np.stack([lo, up]))
    (a.dir / f'candidate-{a.index}-report.json').write_text(json.dumps(rep, indent=1) + '\n')
    print(json.dumps(rep, indent=1))


def cmd_continent(a, cls, info):
    """Believable continental terrain on a placed candidate: Angara-measured geography, native patch quilting."""
    from coast import render_words, NativeModel
    from native import Angara
    from geography import synthesize, Quilter, validate
    from check import geography
    src = json.loads((a.dir / 'manifest.json').read_text())
    c = src['candidates'][a.index]
    land, mt, fo = np.load(a.dir / f'candidate-{a.index}.npy')
    pad = 4 * P.K
    def cells(m):
        m = np.pad(m, pad)
        return m.reshape(m.shape[0] // P.K, P.K, m.shape[1] // P.K, P.K).mean((1, 3)) > 0.5
    t = canon.Terrain(canon.ROOT)
    cache = Path(a.cache) / 'angara.pkl'
    A = pickle.loads(cache.read_bytes()) if cache.exists() else Angara(t, NativeModel(t))
    if not cache.exists():
        cache.write_bytes(pickle.dumps(A))
    A._terrain = t
    g = synthesize(cells(land), cells(mt), cells(fo), seed=a.seed)
    q = Quilter(A)
    lo, up, cur = q.tile(g, seed=a.seed)
    stem = a.dir / f'candidate-{a.index}-continent-s{a.seed}'
    render_words(t, lo, up, scale=2).save(f'{stem}.png')
    np.save(f'{stem}-words.npy', np.stack([lo, up]))
    np.save(f'{stem}-classes.npy', g)
    c['landmass'] = P.Landmass(c['name'], land, mt, fo)
    rep = dict(candidate=a.index, seed=a.seed, origin_px=[c['x'] - 4 * canon.CELL, c['z'] - 4 * canon.CELL],
               geography=geography(cls, c, info['apojii']['bbox_px'][2], src['args'].get('clearance', 64)),
               terrain=validate(A, g, lo, up, cur, q),
               note='Words keep the attribute bits (high bits) of the Angara cells they were copied from; '
                    'encounter/area attributes must be reassigned for Namaris before integration.')
    Path(f'{stem}-report.json').write_text(json.dumps(rep, indent=1) + '\n')
    print(json.dumps(rep, indent=1))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--cache', default='/tmp/worldforge', help='local cache dir (never commit)')
    sub = p.add_subparsers(required=True)

    def lm_args(s):
        s.add_argument('--name', default='Namaris')
        s.add_argument('--shape', type=int, default=1)
        s.add_argument('--width', type=int, default=2304)
        s.add_argument('--height', type=int, default=2560)
        s.add_argument('--image', help='import a design (PNG/NPY, 4 px per sample)')
        s.add_argument('--clearance', type=int, default=64)
        s.add_argument('--out', type=Path, required=True)
    s = sub.add_parser('survey')
    s.add_argument('--out', type=Path, required=True)
    s.set_defaults(func=cmd_survey)
    s = sub.add_parser('place')
    lm_args(s)
    s.add_argument('--scales', type=float, nargs='+', default=[1.0, 0.85, 0.7])
    s.add_argument('--top', type=int, default=6)
    s.set_defaults(func=cmd_place)
    s = sub.add_parser('archipelago')
    lm_args(s)
    s.add_argument('--pieces', type=int, default=4)
    s.add_argument('--channel', type=int, default=128)
    s.set_defaults(func=cmd_archipelago)
    s = sub.add_parser('continent', help='believable continental terrain (Angara reference) on a candidate')
    s.add_argument('--dir', type=Path, required=True)
    s.add_argument('--index', type=int, default=0)
    s.add_argument('--seed', type=int, default=0)
    s.set_defaults(func=cmd_continent)
    s = sub.add_parser('tile')
    s.add_argument('--dir', type=Path, required=True)
    s.add_argument('--index', type=int, default=0)
    s.add_argument('--seed', type=int, default=0)
    s.set_defaults(func=cmd_tile)
    a = p.parse_args()
    Path(a.cache).mkdir(parents=True, exist_ok=True)
    out = getattr(a, 'out', None) or a.dir
    out.mkdir(parents=True, exist_ok=True)
    cls, info = canon.load(cache=Path(a.cache) / 'canon.npz')
    a.func(a, cls, info)


if __name__ == '__main__':
    main()
