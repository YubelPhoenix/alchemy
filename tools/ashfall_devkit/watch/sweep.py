#!/usr/bin/env python3
"""Plays only what we made: stands at the door of each of our places, talks to everybody, steps on everything, goes through every door once, and looks at each scene as scenewatch.py does.
(The author, 24 December 2026, of playing the whole game by machine: "because this is going to take a very long time and we have alot of things we have to do".)
    sweep.py [SCENE ...] [--at STAGE] [--out DIR]      STAGE is one of STAGES, late by default; exit 1 when something is found"""
import json, signal, sys, time
from contextlib import contextmanager
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import waived
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import play, story, scenewatch
STAGES = {'early': ([], []), 'late': (['FLAG_COLOSSO_OVER'], []), 'below': (['FLAG_COLOSSO_OVER', 'FLAG_LOWER_WORLD_DOOR_OPEN', 'FLAG_LOWER_WORLD_PARTY_BELOW', 'FLAG_NERETH_DOOR_SEEN', 'FLAG_VENUS_LIGHTHOUSE_PARTY_RETURNED'], [])}
FIRST_OURS = 0xba; KNOWN = HERE/'sweep_known.json'
def ours(): return [n for n in play.SCENES if n and story.Story.rowof(n) >= FIRST_OURS and not n.startswith(('AnotherVale', 'NorthroadCaerVarethIn', 'EditorExport'))]
def doorsteps(scene, doors=None, most=4):
    """squares beside a door or an exit, those from which most of the place can be walked first (a loaded game keeps its own place, so he is put on one)"""
    import core, sim
    m = core.Map(str(play.ROOT), story.Story.rowof(scene)); W = range(m.gx0, m.gx1); H = range(m.gz0, m.gz1); out = {}; done = set()
    for z in H:
        for x in W:
            if m.kind(m.cell(x, z)) != 'event' or doors and m.cell(x, z)['behavior'] not in doors: continue
            for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                c = (x+a, z+b)
                if not m.in_bounds(*c) or m.kind(m.cell(*c)) not in ('walkable', 'elevation') or c in done: continue
                r = sim.reach(m, [c], strict=False)[0]; done |= {q for q in r if abs(q[0]-c[0])+abs(q[1]-c[1]) < 4}; out[c] = len(r)
    return sorted(out, key=lambda c: -out[c])[:most]
class Visitor(story.Story):
    def __init__(s, scene, at, stage):
        s.log_ = []; s.maps = {}; s.pictures = None; s.words = 0; s.through = set(); s.known = set(); s.since = 0; s.sums = {}; s.film = None
        on, off = STAGES[stage]; play.Game.__init__(s, scene, 1, (at[0]*16+8, at[1]*16+8), on=on, off=[0x160, *off]); s._cmd('blind 40')
    def free(s):
        r = super().free()
        if s.film is not None and (not s.film or s.frames-s.film[-1]['f'] >= 10): q = scenewatch.look(s, s.frames/60); q['f'] = s.frames; s.film.append(q)
        return r
@contextmanager
def closing_visitor(scene, at, stage):
    visitor = Visitor(scene, at, stage)
    try:
        yield visitor
    finally:
        visitor.stop()


class NoMoreEntrances(Exception):
    """A valid door list has fewer than four entries."""


def visit(scene, stage, out, limit=70, budget=70, start=0, tried=None):
    def late(*_):
        raise TimeoutError(f'gave up after {budget+40} s')

    previous = signal.signal(signal.SIGALRM, late)
    try:
        signal.alarm(budget+40)
        return _visit(scene, stage, out, limit, budget, start, tried)
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)


def _visit(scene, stage, out, limit, budget, start, tried):
    t0 = time.monotonic()
    spots = doorsteps(scene)
    if not spots and start:
        raise NoMoreEntrances
    if story.Story.rowof(scene) < FIRST_OURS and spots:
        # Some original maps include isolated event tiles. Prefer actual exits.
        with closing_visitor(scene, spots[0], stage) as probe:
            doors = {sub for k, sub, v in probe.triggers() if k & 15 == 1}
        spots = doorsteps(scene, doors) or spots
        if tried is not None:
            if start >= len(spots):
                raise NoMoreEntrances
            spots = spots[start:start+1]

    for at in spots:
        with closing_visitor(scene, at, stage) as g:
            if g.scene() != scene or not g.me() or g.me().x <= 8:
                continue
            g.save_state(5)
            try:
                g.settle(420)
            except story.Stuck:
                if at != spots[-1]:
                    continue
            if g.scene() == scene:
                g.load_state(5)
                return interact(g, scene, out, limit, budget, t0, tried)
    return [('starting', 'no door to stand beside')], 0


def interact(g, scene, out, limit, budget, t0, tried):
    found = []
    n = 0
    try:
        g.film = []; g.settle(420); found += [('arriving', x[2]) for x in scenewatch.judge(g.film)]; g.save_state(); tried = set() if tried is None else tried
        if g.scene() != scene: found.append(('arriving', 'he is taken to '+g.scene())); return found, 0
        while True:
            # Inspect the remaining work before deciding whether a limit
            # interrupted coverage. Finishing exactly at the limit is fine.
            m = g.ground()
            q = g.me()
            prev = g.paths(m, q.cell, g.blocked())
            pending = [t for t in g.things(m, prev) if t[:2] not in tried]
            if not pending:
                break
            if n >= limit or time.monotonic() - t0 >= budget:
                reason = (f'interaction limit ({limit})' if n >= limit
                          else f'time budget ({budget}s)')
                sample = ', '.join(f'{kind} {num}' for kind, num, _ in pending[:5])
                found.append(('incomplete', f'{reason} reached with {len(pending)} pending: {sample}'))
                break
            order = {'talk': 0, 'look': 1, 'step': 2, 'exit': 3}
            t = min(pending, key=lambda item: (
                order[item[0]],
                min(abs(x-q.cell[0]) + abs(z-q.cell[1]) for x, z in item[2])))
            tried.add(t[:2])
            n += 1
            g.film = []
            name = f'{t[0]} {t[1]}'
            try: r = g.do(t)
            except story.Stuck as e: found.append((name, 'never ends: '+str(e))); pic(g, out, scene, name); g.load_state(); continue
            bad = scenewatch.judge(g.film) if g.scene() == scene else [b for b in scenewatch.judge([f for f in g.film if f['scene'] == scene]) if b[0] != 'no end']
            for b in bad: found.append((name, b[2]))
            if bad: pic(g, out, scene, name)
            if r is False: found.append((name, 'cannot be reached though the ground says so'))
            if r == 'gone':
                found.append(('incomplete', f'{name}: NPC disappeared before conversation'))
            elif r is not True and r is not False and r != 'silent':
                found.append(('incomplete', f'{name}: {r}'))
            if r == 'silent': found.append((name, 'he is spoken to and says nothing'))
            if t[0] == 'step' and r is True and g.scene() == scene: g.through.add((scene, t[1]))
            if g.scene() != scene or not g.field(): g.load_state()
            else: g.save_state()
    except story.Stuck as e: found.append(('arriving', 'never ends: '+str(e))); pic(g, out, scene, 'arriving')
    except Exception as e:
        import traceback
        found.append(('the check itself', f'{type(e).__name__}: {str(e)[:90]} in '+' < '.join(f.name for f in traceback.extract_tb(e.__traceback__)[::-1][:5])))
    return found, n
def pic(g, out, scene, name):
    if out: g.frame(out/f'{scene}-{name.replace(" ", "")}.png')
def visit_all(scene, stage, out):
    """the original's towns are in pieces (ledges, stairs, houses with several doors): from every way in, and a thing counts as out of reach when no way in leads to it"""
    if story.Story.rowof(scene) >= FIRST_OURS: return visit(scene, stage, out)
    done, shut, found, n = set(), {}, [], 0
    for k in range(4):
        try:
            f, m = visit(scene, stage, out, start=k, tried=done)
        except NoMoreEntrances:
            break
        except (Exception, SystemExit) as error:
            f, m = [('the check itself', f'{type(error).__name__}: {error}')], 0
        n += m
        for name, what in f:
            if name in ('starting', 'the check itself', 'incomplete'):
                found.append((name, f'entrance {k+1}: {what}'))
                continue
            if what.startswith('cannot be reached'): shut[name] = what; done.discard((name.split()[0], int(name.split()[1])))
            else: found.append((name, what))
    return found+[(k, v) for k, v in shut.items() if (k.split()[0], int(k.split()[1])) not in done], n
def job(a):
    try: return a[0], visit_all(*a)
    except (Exception, SystemExit) as e: return a[0], ([('the check itself', f'{type(e).__name__}: {str(e)[:120]}')], 0)      # a worker that dies would leave the pool waiting for ever
def main(a):
    out = None; stage = 'late'
    if '--out' in a: i = a.index('--out'); out = Path(a[i+1]); out.mkdir(parents=True, exist_ok=True); del a[i:i+2]
    if '--at' in a: i = a.index('--at'); stage = a[i+1]; del a[i:i+2]
    from multiprocessing import Pool
    BELOW = ('NorthroadPortVeylan', 'NorthroadVeylan', 'NorthroadEldermere', 'NorthroadDunrath', 'NorthroadCaer', 'NorthroadHollow', 'NorthroadSepulcher', 'HarbourMercy', 'Bleak', 'Weigh', 'Mire', 'Silent', 'Threshold', 'LaidTable', 'SaltVein', 'DeepBerth', 'Shoal', 'Lockworks', 'RiftScar', 'LastQuays')
    both = '--all' in a; a = [q for q in a if q != '--all']          # Weyard after Colosso, Nereth once they are below
    bad = 0; known = json.loads(KNOWN.read_text()) if KNOWN.is_file() else []; keep = '--accept' in a; a = [q for q in a if q != '--accept']; every = []
    scenes = a or ours()
    if not scenes:
        print('LOOK AT: no scenes selected', flush=True)
        return 1
    with Pool(2) as p:
        for scene, (found, n) in p.imap(job, [(s, 'below' if both and s.startswith(BELOW) else stage, out) for s in scenes], 1):
            # Only completed checks can be waived. An empty second entrance
            # is fine if another entrance allowed interactions in this scene.
            seen = []
            if not n:
                seen.append(('nothing', 'no interactions tested in this scene'))
            for k, v in dict.fromkeys(found):
                entry = f'{scene} {k}: {v}'
                if not n or k in ('starting', 'the check itself', 'nothing', 'incomplete'):
                    seen.append((k, v))
                else:
                    every.append(entry)
                    if entry not in known:
                        seen.append((k, v))
            bad |= bool(seen)
            print(f'{"LOOK AT" if seen else "ok     "} {scene}: {n} things tried',
                  *(f'\n     {k}: {v}' for k, v in seen), flush=True)
    if keep and every:
        waived.save(KNOWN, sorted(set(known+every)))
    return bad
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
