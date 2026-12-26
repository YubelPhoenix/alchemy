#!/usr/bin/env python3
"""Watches everything that can happen in a place, with every picture drawn, and keeps a sheet of it to be looked at. (The author, 25 December 2026: "the tools you made didnt catch
this".) It talks to everybody, looks at everything and steps on everything as sweep.py does, and asks three things more of each scene:
  double    two people with one and the same figure standing on one screen while somebody talks
  flash     the picture jumps to another colour and back within half a second
  music     the song changes though he has not left the place
    watchall.py [SCENE ...] [--at STAGE] [--set all] [--out DIR]
--set all: with every story flag set that the place's own code asks about; without it the place is met for the first time.
What was said is kept in said.json, so that lines nobody has ever heard can be listed:
    watchall.py unheard DIR [DIR ...]"""
import collections, json, re, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import audit, play, scenewatch, story, sweep
MESSAGE = 0x1d8                                     # Field: the number of the line to be shown next


def jumps(c, far=26, back=30):
    """frames at which the mean colour leaves and comes back to where it was: c is a list of (r, g, b)"""
    c = np.asarray(c, int); out = []; i = 3
    while i < len(c)-back:
        a = c[i-1]
        if np.abs(c[i]-a).max() >= far and np.abs(c[i-3]-a).max() < 6:
            for k in range(1, back):
                if np.abs(c[i+k]-a).max() < 8: out.append((i, k, tuple(int(v) for v in c[i]))); i += k; break
        i += 1
    return out


class Eye(sweep.Visitor):
    sym = songs = None
    def __init__(s, scene, at, stage, more=()):
        s.log_ = []; s.maps = {}; s.pictures = None; s.words = 0; s.through = set(); s.known = set(); s.since = 0; s.sums = {}; s.film = None; s.keep = []; s.lines = set(); s.last = None
        on, off = sweep.STAGES[stage]; on = [*on, *more]+([0xea0] if stage == 'below' else [])
        play.Game.__init__(s, scene, 1, (at[0]*16+8, at[1]*16+8), on=on, off=[0x160, *off], edit=lambda b: struct.pack_into('<h', b, play.sp.SAVEBLOCK_OFF+audit.RETURN_MUSIC, -1))
    def free(s):
        r = story.Story.free(s); f = s.field()
        if f and s.film is not None:
            if not s.film or s.frames-s.film[-1]['f'] >= 10:
                q = scenewatch.look(s, s.frames/60); q['f'] = s.frames; q['song'] = Eye.songs.get(s.word(Eye.sym['gMPlayInfo_BGM'])); q['looks'] = {p.id: p.look for p in s.people() if p.seen and p.look}; s.film.append(q)
                n, = struct.unpack('<H', s.rd(f+MESSAGE, 2))
                if q['box']: s.lines.add(n)
                if s.last is None or (q['box'], n) != s.last[0] or s.frames-s.last[1] > 90 and q['busy']: s.last = ((q['box'], n), s.frames); s.keep.append((s.frames, s.frame()))
        return r


def more(film):
    """what scenewatch.judge() does not ask"""
    out = []; base = film[0]['song'] if film else None; run = collections.Counter(); told = set()
    for q in film:
        if q['song'] and base and q['song'] != base and q['scene'] == film[0]['scene'] and q['song'] not in told: told.add(q['song']); out.append(('music', q['t'], f'the song goes from {audit.SONGS.get(base, base)} to {audit.SONGS.get(q["song"], q["song"])}'))
        if not q['box'] or not q['camera']: continue
        near = {p['id']: p for p in q['people'] if p['seen'] and abs(p['x']-q['camera'][0]) < 128 and -76 < p['z']-p['y']-q['camera'][1] < 90}; same = collections.defaultdict(list)
        for i in near:
            if q['looks'].get(i): same[q['looks'][i]].append(i)
        for k, v in same.items():
            if len(v) > 1:
                run[k] += 1
                if run[k] == 4: out.append(('double', q['t'], f'people {" and ".join(map(str, v))} are the same figure ({k})'))
    return out


def flags_of(scene):
    """every flag of ours the code of this place names"""
    t = ''
    for p in (play.SRC/'scene').glob('*.c'):
        q = p.read_text(errors='ignore')
        if re.search(rf'\b{scene}_\w+\(|SceneId_{scene}\b', q): t += q+''.join((p.parent/i).read_text(errors='ignore') for i in re.findall(r'#include "(\w+\.inc)"', q) if (p.parent/i).is_file())
    return sorted(f for f in set(re.findall(r'\bFLAG_\w+', t)) if 0x800 <= play.FLAGS.get(f, 0) < 0x1000)


def visit(scene, stage, out, full, limit=60):
    on = flags_of(scene) if full else (); spots = sweep.doorsteps(scene); g = None; found = []
    for at in spots:
        try: g = Eye(scene, at, stage, on)
        except Exception as e: found = [('starting', repr(e)[:90])]; g = None; continue
        try:
            g.film = []; g.settle(420)
            if g.scene() == scene: break
        except story.Stuck as e: found = [('starting', str(e)[:90])]
        if at != spots[-1]: g.stop(); g = None
    if g is None: return found or [('starting', 'no door to stand beside')], set(), 0
    n = 0; tried = set(); rows = []
    def close(name, r=None):
        c = [tuple(bytes.fromhex(v)) for v in g._cmd('light').split()]; film = [q for q in g.film if q['scene'] == scene]; bad = [b for b in scenewatch.judge(film) if b[0] != 'no end' or g.scene() == scene]+more(film)
        for b in bad: found.append((name, b[0]+': '+b[2]))
        for i, k, col in jumps(c): found.append((name, f'flash: {k} frames of {col} after {i/60:.1f} s of {len(c)/60:.1f}'))
        if r is not None and r is not True:
            found.append((name, 'cannot be reached' if r is False else str(r)))
        if len(g.keep) > 1: rows.append((name, [p for _, p in g.keep]))
        g.keep = []; g.last = None
    try:
        close('arriving'); found = [f for f in found if 'flash' not in f[1] or 'of (0, 0, 0)' not in f[1]]; g.save_state()
        while g.scene() == scene:
            m = g.ground(); q = g.me(); prev = g.paths(m, q.cell, g.blocked()); T = [t for t in g.things(m, prev) if t[:2] not in tried and t[0] != 'exit']
            if not T: break
            if n >= limit:
                found.append(('incomplete', f'{len(T)} interactions pending at limit {limit}'))
                break
            t = min(T, key=lambda t: ({'talk': 0, 'look': 1, 'step': 2}[t[0]], min(abs(c[0]-q.cell[0])+abs(c[1]-q.cell[1]) for c in t[2]))); tried.add(t[:2]); n += 1; g.film = []; r = None
            try: r = g.do(t)
            except story.Stuck as e: found.append((f'{t[0]} {t[1]}', 'never ends: '+str(e)[:90])); close(f'{t[0]} {t[1]}'); g.load_state(); continue
            close(f'{t[0]} {t[1]}', r)
            if t[0] == 'step' and r is True and g.scene() == scene: g.through.add((scene, t[1]))
            if g.scene() != scene or not g.field(): g.load_state()
            else: g.save_state()
    except Exception as e: found.append(('the check itself', repr(e)[:110]))
    finally: lines = g.lines; g.stop()
    if not n:
        found.append(('incomplete', 'no interactions tested in this scene'))
    if rows and out:
        W = 8; flat = [(name if not i else '', p) for name, P in rows for i, p in enumerate(P[:32])]
        for part in range(0, len(flat), 64):
            F = flat[part:part+64]; c = Image.new('RGB', (240*W, 160*-(-len(F)//W))); d = ImageDraw.Draw(c)
            for i, (name, p) in enumerate(F):
                c.paste(p, (i % W*240, i//W*160))
                if name: d.rectangle((i % W*240, i//W*160, i % W*240+60, i//W*160+11), fill=(255, 220, 0)); d.text((i % W*240+2, i//W*160), name, fill=(0, 0, 0))
            c.save(Path(out)/f'{scene}{"-all" if full else ""}-{part//64}.png')
    return found, lines, n


def job(a):
    scene, stage, out, full = a; Eye.sym = audit.symbols(); rom = Path(play.ROM).read_bytes(); Eye.songs = {}
    for i in range(260): Eye.songs.setdefault(struct.unpack_from('<I', rom, Eye.sym['gSongTable']-0x08000000+i*8)[0], i)
    try: return scene, *visit(scene, stage or ('below' if audit.below(scene) else 'late'), out, full)
    except (Exception, SystemExit) as e: return scene, [('the check itself', repr(e)[:110])], set(), 0


def unheard(dirs):
    heard = set()
    for d in dirs: heard |= {n for v in json.loads((Path(d)/'said.json').read_text()).values() for n in v}
    for name, n in re.findall(r'msgctxt "(Msg\w+)"\nmsgid "(\d+)"', (play.ROOT/'games/tbs/text/en.po').read_text()):
        if int(n) >= 10632 and int(n) not in heard and int(n)+1 not in heard: print(n, name)


def main(a):
    if a[:1] == ['unheard']: return unheard(a[1:])
    from multiprocessing import Pool
    opt = {k: a[a.index(k)+1] for k in ('--at', '--set', '--out') if k in a}; names = [x for i, x in enumerate(a) if not x.startswith('--') and (not i or a[i-1] not in opt)] or sweep.ours()
    out = Path(opt.get('--out', '/tmp/watchall')); out.mkdir(parents=True, exist_ok=True); said = {}; bad = 0
    with Pool(2) as p:
        for scene, found, lines, n in p.imap_unordered(job, [(s, opt.get('--at'), str(out), '--set' in opt) for s in names]):
            said[scene] = sorted(lines); (out/'said.json').write_text(json.dumps(said)); found = list(dict.fromkeys(found)); bad += len(found); print(f'{scene}: {n} things'+''.join(f'\n   {k}: {v}' for k, v in found), flush=True)
    return bool(bad)
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
