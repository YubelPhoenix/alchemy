#!/usr/bin/env python3
"""Another Vale flight: recover authored house identities from native OAM.

Read-only Campaignforge replay. Compare the published renderer's camera line
and OAM with the source camera assets, and match each building's projected
cells across LODs. This is hardware-attribute evidence, not PPU occlusion,
subjective art, physical hardware performance or audio verification.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit'))
sys.path.insert(0, str(ROOT / 'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
from visualforge import jump

FILM = 0x02010000
LINES = 161
LINE_BYTES = 13 * 4
LINE_BANK = LINES * LINE_BYTES
OAM_OFFSET = 2 * LINE_BANK + 2 * LINES * 8 + 2 * LINES * 4
SAMPLE_Y = 100
HORIZON = 40


def camera_signature(cam):
    cx, cy, sn, cs, height, _ = cam
    scale = height * ((1 << 14) // (SAMPLE_Y - HORIZON)) >> 14
    z = scale * 130 >> 4
    pa, pc = cs * scale >> 14, sn * scale >> 14
    return (pa & 65535, pc & 65535,
            (cx + (272 << 8) + (sn * z >> 10) - 120 * pa) & 0xffffffff,
            (cy - (290 << 8) - (cs * z >> 10) - 120 * pc) & 0xffffffff)


def projection(cam, item, haze):
    cx, cy, sn, cs, height, _ = cam
    x, y, kind, flip = item
    dx, dy = ((x << 8) - cx) >> 4, ((y << 8) - cy) >> 4
    z = ((sn >> 2) * dx - (cs >> 2) * dy) >> 16
    if not 56 <= z < 1120:
        return None
    limit = min(1120, max(360, (cy >> 8) - 290 - 48))
    fog = min(16, max(0, ((z - 120) * ((16 << 12) // (limit - 120)) + 2048) >> 12))
    fog += ((16 - fog) * haze + 8) // 16
    if z >= limit or fog >= 15:
        return None
    x = ((cs >> 2) * dx + (sn >> 2) * dy) >> 16
    if abs(x) > z * 2:
        return None
    k = 130 * 256 // z
    sx = 120 + ((x * k + 128) >> 8)
    sy = HORIZON + ((height * k + 32768) >> 16)
    half = 32 if kind == 3 else 64
    if sx + (half * k >> 8) < 0 or sx - (half * k >> 8) > 240 or sy - (128 * k >> 8) > 160:
        return None
    return z, k, sx, sy, kind, flip


def candidates(p):
    """Possible emitted cells grouped by LOD, independent of palette/affine allocation."""
    z, k, sx, sy, kind, flip = p
    for level in range(3):
        kk = k << level
        if kk > 500:
            continue
        width = 32 if level == 2 else 64
        twice = int(kk > 256)
        half = width // 2 << twice
        pixels = (width // 2 * kk >> 8) + 1
        two = level == 0 and kind != 3
        cells = (4 if two else 2) if level == 0 else 1
        pa = (z * 256 // 130) >> level
        if cells > 1:
            pa = pa * 62 >> 6
        for slot in (range(2) if level == 0 else (0,)):
            attrs = set()
            for c in range(cells):
                row = c >> 1 if two else c
                up = (32 if row else 96) if level == 0 else 32 if level == 1 else 16
                at = sy - ((up * kk + 128) >> 8)
                off = (32 if (c & 1) != flip else -32) * kk if two else 0
                x = sx + (off >> 8)
                if at - pixels >= 160 or at + pixels <= 0 or x - pixels >= 240 or x + pixels <= 0:
                    continue
                x = sx + ((off + 128) >> 8) if two else sx
                tile = slot * 256 + c * 64 if level == 0 else 512 + kind * 64 if level == 1 else 768 + kind * 16
                attrs.add(((at - half) & 255 | 0x100 | twice * 0x200,
                           (x - half) & 511 | (2 if level == 2 else 3) << 14,
                           tile, -pa if flip else pa, pa))
            if attrs:
                yield frozenset(attrs)


def groups(raw):
    words = list(struct.iter_unpack('<4H', raw))
    found = defaultdict(set)
    for a0, a1, a2, _ in words:
        if a0 & 0x100 and a2 & 1023 < 832:
            group = (a1 >> 9) & 31
            pa, pd = (struct.unpack('<h', struct.pack('<H', words[group * 4 + i][3]))[0] for i in (0, 3))
            found[group].add((a0, a1 & 0xc1ff, a2 & 1023, pa, pd))
    return list(map(frozenset, found.values()))


def match(cam, items, haze, raw):
    options = {i: set(candidates(p)) for i, item in enumerate(items)
               if item[2] < 4 and (p := projection(cam, item, haze)) is not None}
    options = {i: v for i, v in options.items() if v}
    actual = []
    unknown = []
    for group in groups(raw):
        ids = [i for i, opts in options.items() if group in opts]
        if len(ids) == 1:
            actual.extend(ids)
        else:
            unknown.append(ids)
    return dict(expected=sorted(options), actual=sorted(actual), unknown=unknown,
                missing=sorted(set(options)-set(actual)))


def fade_amount(frame, frames, grey):
    """Film_Fade's native integer 0..32 palette blend."""
    fade_in, fade_out = (24, 120) if grey else (40, 36)
    if frame < fade_in:
        return 32 - frame * 32 // fade_in
    if frame >= frames - fade_out:
        return (frame - (frames - fade_out) + 1) * 32 // fade_out
    return 0


def review(rows, expected_frames, unresolved=()):
    observed = {r['shot_frame'] for r in rows}
    gaps = sorted(set(range(expected_frames)) - observed)
    failures = [r for r in rows if r['unknown'] or r.get('unexpected_blank') or (r['missing'] and not r.get('fully_faded')) or len(r['actual']) != len(set(r['actual']))]
    faded = [r for r in rows if r['missing'] and r.get('fully_faded')]
    discontinuities = [(a['frame'], b['frame']) for a, b in zip(rows, rows[1:])
                       if b['frame'] != a['frame'] + 1 or b['shot_frame'] != a['shot_frame'] + 1]
    deltas = sorted(r['rgb_delta'] for r in rows if r.get('rgb_delta') is not None)
    return dict(status='review' if failures else 'unresolved' if gaps or unresolved or discontinuities else 'continuous',
                frames=len(rows), unique_shot_frames=len(observed), gaps=gaps,
                failures=failures, fully_faded_missing=faded, discontinuities=discontinuities,
                rgb_delta_p95=round(deltas[int(.95*(len(deltas)-1))], 3) if deltas else None,
                largest_rgb_jumps=sorted((dict(frame=r['frame'], delta=r['rgb_delta']) for r in rows if r.get('rgb_delta') is not None), key=lambda r: r['delta'], reverse=True)[:5], identities=sorted({i for r in rows for i in r['actual']}))


def run(args):
    assets = ROOT / 'games/tbs/src/graphics/another_vale_film'
    items = list(struct.iter_unpack('<4h', (assets/'items.gfx').read_bytes()))
    path = list(struct.iter_unpack('<6i', (assets/('camE.gfx' if args.grey else 'camA.gfx')).read_bytes()))
    signatures = defaultdict(list)
    for i, cam in enumerate(path):
        signatures[camera_signature(cam)].append(i)
    inputs = [args.rom, args.route, Path(args.host), assets/'items.gfx',
              assets/('camE.gfx' if args.grey else 'camA.gfx'),
              ROOT/'games/tbs/src/field/another_vale_film.c']
    hashes = {str(p.resolve()): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    route = json.loads(args.route.read_text())
    timeline = route['combat']['psy']['timeline']
    digest = hashlib.sha256(args.rom.read_bytes()).hexdigest()
    if digest != route['rom_sha256']:
        raise ValueError('replay ROM identity mismatch')
    rows, unresolved = [], []
    previous = None
    with HeadlessSession(args.rom, args.work, host=args.host) as session:
        bus = session.gdb()
        pos = 0
        for f in range(args.first, args.last+1):
            pos = session.replay_until(timeline, f, pos)
            display = int.from_bytes(bus.read(0x04000000, 2), 'little')
            if display & 0x1007 != 0x1001 or not display & 0x400:
                continue
            raw = bus.read(0x07000000, 1024)
            shadows = bus.read(FILM + OAM_OFFSET, 2048)
            ids = set()
            for bank in range(2):
                if raw != shadows[bank*1024:(bank+1)*1024]:
                    continue
                line = bus.read(FILM + bank*LINE_BANK + SAMPLE_Y*LINE_BYTES, 16)
                ids.update(signatures.get(struct.unpack('<4I', line), []))
            if len(ids) != 1:
                unresolved.append(dict(frame=f, camera_candidates=sorted(ids)))
                continue
            i = ids.pop()
            haze = 0
            if args.grey:
                t = min(256, max(0, (i - 160) * 256 // 380))
                haze = (t * t // 256 * (768 - 2 * t) // 256) * 16 >> 8
            row = dict(frame=f, shot_frame=i, **match(path[i], items, haze, raw))
            im = session.frame()
            uniform = im.getextrema() in (((0, 0),)*3, ((255, 255),)*3, ((248, 248),)*3)
            # At 31/32 towards black, 5-bit channels truncate to zero.
            row['fully_faded'] = uniform and fade_amount(i, len(path), args.grey) >= (32 if args.grey else 31)
            row['unexpected_blank'] = uniform and not row['fully_faded']
            row['pixel_sha256'] = hashlib.sha256(im.tobytes()).hexdigest()
            row['rgb_delta'] = round(jump(previous, im), 3) if previous is not None and rows[-1]['frame']+1 == f else None
            previous = im
            rows.append(row)
    if any(hashlib.sha256(Path(p).read_bytes()).hexdigest() != h for p,h in hashes.items()):
        raise ValueError('input changed during replay')
    result = dict(rom_sha256=digest, host_sha256=hashlib.sha256(Path(args.host).read_bytes()).hexdigest(),
                  route_sha256=hashlib.sha256(args.route.read_bytes()).hexdigest(),
                  shot='grey' if args.grey else 'burning',
                  source_sha256={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in (assets/'items.gfx', assets/('camE.gfx' if args.grey else 'camA.gfx'),
                                           ROOT/'games/tbs/src/field/another_vale_film.c')}, review=review(rows, len(path), unresolved), unresolved_samples=unresolved, samples=rows)
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'samples'}))
    return {'continuous': 0, 'review': 1, 'unresolved': 2}[result['review']['status']]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rom', type=Path, required=True)
    p.add_argument('--route', type=Path, required=True)
    p.add_argument('--host', required=True)
    p.add_argument('--work', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--grey', action='store_true')
    p.add_argument('--first', type=int, default=1050)
    p.add_argument('--last', type=int, default=1680)
    return run(p.parse_args(argv))


if __name__ == '__main__':
    sys.exit(main())
