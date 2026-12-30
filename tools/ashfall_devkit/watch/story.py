#!/usr/bin/env python3
"""Plays the game from a new cartridge, by goals and not by timings: go there, talk to him, use that door; and stops with a picture and the reason where it cannot go on.
(The author, 24 December 2026: "i dont have the time to play thorugh things currently. it it finds issues it we can fix it".)
    story.py play [CHAPTER ...] [--out DIR]     chapters are in story_route.py, in order; each ends in a state the next one starts from; exit 1 when it is stuck or something looks wrong
Only the buttons are used: nothing is written into the game. While it plays, every scene is also looked at the way scenewatch.py does."""
import collections, json, math, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import play
from play import HeadlessSession, Game, SCENES
sys.path[:0] = [str(play.ROOT/'tools/qa'), str(play.ROOT/'tools/qa/collision')]
from functools import lru_cache
import re
import struct


def _number(token, names):
    token = token.strip()
    if re.fullmatch(r'0[xX][\da-fA-F]+|[0-9]+', token):
        return int(token, 16 if token.lower().startswith('0x') else 10)
    return names.get(token)


@lru_cache(maxsize=1)
def exit_tables(root):
    """Read direct SCENE_EXIT declarations. Never guess a dynamic route."""
    base = root / 'games/tbs'
    def clean(path):
        return re.sub(r'/\*.*?\*/|//[^\n]*', '', path.read_text(errors='replace'), flags=re.S)

    def constants(text):
        pairs = re.findall(r'\b(\w+)\s*=\s*(0[xX][\da-fA-F]+|\d+)\s*(?=[,}])', text)
        return {key: _number(value, {}) for key, value in pairs}

    header = base / 'include/scene_exits.h'
    if not header.is_file():
        return {}
    names = constants(clean(header))
    tables = {}
    for path in (base / 'src/scene').rglob('*'):
        if path.suffix not in ('.c', '.inc'):
            continue
        text = clean(path)
        if 'SCENE_EXITS(' not in text:
            continue
        local = constants(text)
        values = {**names, **local}
        for block in re.finditer(r'SCENE_EXITS\((\w+)\)(.*?)(?=SCENE_EXITS\(|SCENE_EXITS_END|\};|\Z)', text, re.S):
            source, body = block.groups()
            rows = []
            for entry in re.finditer(r'SCENE_EXIT(_UNLESS)?\(([^()]*)\)', body):
                args = [x.strip() for x in entry[2].split(',')]
                if len(args) != (4 if entry[1] else 3):
                    continue
                key, target, slot = args[:3]
                rows.append((_number(key, values), target, _number(slot, values),
                             args[3] if entry[1] else None))
            if rows:
                tables.setdefault(source, []).append(rows)
    return tables


def expected_exit(game, scene, behavior):
    kinds = {v for k, sub, v in game.triggers() if k & 15 == 1 and sub == behavior}
    if len(kinds) != 1:
        return None
    kind = kinds.pop()
    tables = exit_tables(play.ROOT).get(scene, [])
    if len(tables) != 1:
        return None
    for key, target, slot, unless in tables[0]:
        if key is None:
            return None
        if key not in (kind, 0xff):
            continue
        if unless:
            flag = _number(unless, play.FLAGS)
            if flag is None:
                return None
            if game.flag(flag):
                continue
        if slot is not None and target in play.SCENES:
            return target, slot
        return None
    return None


def verify_exit(game, expected):
    if expected is None:
        return 'exit destination not resolved'
    # Same entrance word used by runner/save_patch.py.
    slot = struct.unpack('<H', game.rd(play.SAVEBLOCK + 0x1c2, 2))[0]
    actual = (game.scene(), slot)
    if actual != expected:
        return f'wrong exit: expected {expected}, reached {actual}'
    return True


ROWS = {}
class Stuck(Exception): pass
class Story(Game):
    """a game started from nothing"""
    def __init__(s, work=None, state=None):
        s.tmp = tempfile.TemporaryDirectory(); HeadlessSession.__init__(s, play.ROM, Path(work or s.tmp.name)/'run', None); s.start(); s.log_ = []; s.seen = []; s.maps = {}; s.fights = 0; s.pictures = None; s.words = 0; s.through = set(); s.known = set(); s.since = 0; s.sums = {}; s._cmd('blind 40')
        if state: s.load_state_from(state)
    def me(s): p = s.person(s.leader()); return p
    def leader(s):
        import struct
        f = s.field()
        if not f: return 0
        for i, p in enumerate(struct.unpack('<8I', s.rd(f+0x14, 32))):
            if 0x02000000 <= p < 0x04000000 and s.rd(p+0x54, 1)[0] & 15: return i
        return 0
    def frame(s, path=None):
        """nothing is drawn while he plays (twice as fast, and the game is the same); for a picture, two frames are"""
        s._cmd('blind 0'); s.run(2); im = super().frame(path); s._cmd('blind 40'); return im
    def note(s, t): s.log_.append(f'{s.frames/60:7.1f} s  {s.scene():28s} {t}')
    def shot(s, n):
        if s.pictures: s.frame(Path(s.pictures)/f'{n}.png')
    def fighting(s): return s.scene().startswith('sequence') or not s.field()
    # -- letting things happen
    def free(s):
        """can he be moved?"""
        if s.busy() or not s.field() or s.windows(): return False
        p = s.me(); return bool(p and p.seen and (p.x > 8 or p.z > 8) and s.word(s.field()+0x10))
    def settle(s, limit=240, quiet=.7, a=True):
        """talk through whatever is going on until he can move again; returns when nothing has happened for a moment"""
        calm = 0; t = 0; menu = 0; sign = 0
        while t < limit:
            up = s.windows(); menu = 0 if not up else menu+1 if up >= 5 or menu > 2 else 0          # a talk never has more than three windows
            # Menus and area titles also open windows. Only a message from
            # the requested actor proves that a conversation happened.
            if s.box():
                s.message_seen = True
                if s.speaker() == getattr(s, 'talk_target', None):
                    s.spoke = True
            elif up and s.busy() and getattr(s, 'talk_target', None) is not None and s.speaker() == s.talk_target:
                s.message_seen = s.spoke = True                  # one plain line opens a window of its own, not the field's message box
            if not s.free():
                calm = 0
                if s.field() and menu > 2: s.hold(['B'], 4); s.advance(.3)          # a menu he opened by mistake
                elif up == 1 and s.field() and not s.busy() and sign < 5: s.advance(.25); sign += .25          # a town's name goes away by itself, and a button would open the menu
                elif a and t > 60 and not s.field() and int(t*4) % 5 == 0: s.hold(['B'], 4); s.advance(.18)      # a lost fight asks whether to fight it again, for ever: no
                elif a: s.hold(['A'], 4); s.advance(.18)
                else: s.advance(.25)
                t += .25
            else:
                s.advance(.1); calm += .1; t += .1
                if calm >= quiet:
                    if s.moves(): return
                    calm = 0; s.hold(['A'], 4); s.advance(.4); t += .5             # nothing is said to be going on, yet he does not move: a film, or a wait
        s.shot('stuck'); raise Stuck(f'{s.scene()}: nothing ends after {limit} s (box {s.box()}, speaker {s.speaker()}, windows {s.windows()})')
    def moves(s):
        a = s.me()
        for k in ('LEFT', 'RIGHT', 'UP', 'DOWN'):
            s.hold([k], 5); b = s.me()
            if not s.free() or not b: return False
            if abs(a.x-b.x)+abs(a.z-b.z)+abs(a.y-b.y) > 1: return True
        for k in ('UP', 'DOWN'):                                       # on a ladder he takes a while to begin
            s.hold([k], 40); b = s.me()
            if b and abs(a.z-b.z)+abs(a.y-b.y) > 1: s.advance(.5); return True
        return False
    # -- the ground, as the game holds it at this moment
    def ground(s):
        import core, struct
        f = s.scene(); row = s.rowof(f); s.steps_ = 0
        if row not in s.maps:
            try: s.maps[row] = core.Map(str(play.ROOT), row)
            except SystemExit as e: raise Stuck(f'{f}: no map to walk by ({str(e)[:60]})')
        m = s.maps[row]; raw = b''.join(s.rd(play.CELLS+k*32768, 32768) for k in range(2)); shp = s.rd(0x0202c000, 1024)
        if getattr(m, 'raw', None) == raw+shp: return m
        m.raw = raw+shp
        m.d['cells'] = m.cells = [(raw[i] | raw[i+1] << 8, raw[i+2], raw[i+3]) for i in range(0, 65536, 4)]; m.d['shapes'] = [list(shp[i:i+4]) for i in range(0, 1024, 4)]; m.edges = {}
        return m
    @staticmethod
    def rowof(scene):
        import re
        if not ROWS: ROWS.update({n: int(i, 0) for n, i in re.findall(r'^\s*scene (\w+),[^@\n]*?,\s*(0x[0-9a-fA-F]+|\d+)\s*(?:@.*)?$', (play.SRC/'field/scenes.s').read_text(), re.M)})
        return ROWS.get(scene, 0)
    def triggers(s):
        """(kind, subject, value) of the rows whose condition holds now"""
        import struct
        t = s.word(s.field()+0x10); out = []
        if not 0x02000000 <= t < 0x0a000000: return out
        raw = s.rd(t, 12*160)
        for i in range(160):
            k, sub, con, v = struct.unpack_from('<IhhI', raw, i*12)
            if k == 0xffffffff: break
            if con != -1 and bool(s.flag(con & 0xfff)) != bool(con & 0x1000): continue
            out.append((k, sub, v))
        return out
    def paths(s, m, start, avoid=()):
        """every square he can walk to from start: {square: the one before it}"""
        import sim
        prev = {start: None}; q = collections.deque([start])
        while q:
            c = q.popleft()
            if c != start and m.kind(m.cell(*c)) == 'event' and (s.scene(), m.cell(*c)['behavior']) not in s.through: continue
            for d, (_, dx, dz) in sim.CARD.items():
                n = (c[0]+dx, c[1]+dz)
                if n in prev or n in avoid or not m.in_bounds(*n): continue
                if (c, d) not in m.edges: m.edges[c, d] = sim.edge(m, *c, d, False)
                if m.edges[c, d]: prev[n] = c; q.append(n)
        return prev
    def blocked(s): me = s.leader(); return {p.cell for p in s.people() if p.id != me and p.id > 7 and p.seen and p.solid}
    def step_to(s, c, tries=90):
        """walk to the middle of a neighbouring square; False when something stops him, 'event' when something begins"""
        t = (c[0]*16+8, c[1]*16+8); sc = s.scene(); last = None; same = 0
        for _ in range(tries):
            if s.busy() or not s.field() or s.scene() != sc: return 'event'
            p = s.me()
            if not p: return 'event'
            dx, dz = t[0]-p.x, t[1]-p.z
            if abs(dx) <= 4 and abs(dz) <= 4: return True
            across = 'RIGHT' if dx > 0 else 'LEFT'; along = 'DOWN' if dz > 0 else 'UP'
            k = [across] if abs(dz) <= 4 else [along] if abs(dx) <= 4 else [across, along]
            if same > 5: k = [[across, along], [along], [across], ['LEFT' if across == 'RIGHT' else 'RIGHT', along], [across, 'UP' if along == 'DOWN' else 'DOWN']][(same-6)//3 % 5]      # on a slope one way may be shut and the next open
            s.hold(k, 4); now = (round(p.x), round(p.z)); same = same+1 if last and abs(now[0]-last[0])+abs(now[1]-last[1]) < 2 else max(0, same-1); last = now
            if same > 24: return False
        return False
    def walk(s, goal, near=False):
        """goal: a square, or a set of them; near: stop beside it. True, False or 'event'"""
        goals = {goal} if isinstance(goal, tuple) else set(goal); bad = set()
        for _ in range(12):
            m = s.ground(); p = s.me(); start = p.cell; prev = s.paths(m, start, (s.blocked() | bad)-goals); want = [c for c in prev if c in goals]
            if not want: return False
            c = want[0]; way = []
            while c is not None: way.append(c); c = prev[c]
            for c in way[::-1][1:]:
                s.walk_target = c
                r = s.step_to(c)
                if r == 'event': return 'event'
                if r is False: bad.add(c); break
            else: return True
        return False
    # -- finding out what there is to do
    def marks(s): return s.rd(play.FLAGBITS, 0x1a0)     # every story flag there is
    def things(s, m, prev):
        """what he could try from here: (kind, number, squares)"""
        T = s.triggers(); out = []; cells = {}
        for c in prev:
            b = m.cell(*c)['behavior']
            if 0 < b < 240: cells.setdefault(b, []).append(c)
        steps = {sub for k, sub, v in T if k & 15 in (1, 2)}
        for b, c in cells.items():
            if b in steps: out.append(('exit' if any(k & 15 == 1 and sub == b for k, sub, v in T) and not any(k & 15 == 2 and sub == b for k, sub, v in T) else 'step', b, c))
        look = {sub & 0xff for k, sub, v in T if k & 15 == 3}
        if look:                                                        # what is examined stands in his way as often as not
            spots = {}
            for x, z in prev:
                for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                    n = (x+a, z+b); q = m.cell(*n) if m.in_bounds(*n) else None
                    if q and q['behavior'] in look: spots.setdefault(q['behavior'], []).append((x, z))
            out += [('look', b, c) for b, c in spots.items()]
        me = s.leader(); talk = {sub & 0xff for k, sub, v in T if k & 15 == 0}
        for p in s.people():
            if p.id == me or p.id < 8 and p.cell == s.me().cell or not p.seen or p.id not in talk: continue
            x, z = p.cell; c = [(x+a*d, z+b*d) for d in (1, 2) for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1)) if (x+a*d, z+b*d) in prev]
            if c: out.append(('talk', p.id, c))
        return out
    def do(s, t):
        """True requires an observed outcome. False means blocked.
        Strings describe attempts that could not confirm the target.
        """
        kind, n, cells = t
        scene = s.scene()
        s.spoke = s.message_seen = False
        s.talk_target = None
        if kind == 'talk':
            for _ in range(4):
                p = s.person(n)
                if not p or not p.seen:
                    s.settle()
                    return 'gone'
                x, z = p.cell
                prev = s.paths(s.ground(), s.me().cell, s.blocked())
                near = [(x+a, z+b) for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1))
                        if (x+a, z+b) in prev] or [c for c in cells if c in prev]
                r = s.walk(near) if near else False
                if r is not True:
                    s.settle()
                    return r
                p = s.person(n)
                if not p or not p.seen:
                    return 'gone'
                q = s.me()
                dx, dz = p.x-q.x, p.z-q.z
                way = ('RIGHT' if dx > 0 else 'LEFT') if abs(dx) > abs(dz) else ('DOWN' if dz > 0 else 'UP')
                s.hold([way], 3)
                if s.busy() or s.scene() != scene:
                    s.settle()
                    return 'event'
                s.talk_target = n
                try:
                    s.hold(['A'], 5)
                    s.advance(.35)
                    s.settle()
                finally:
                    s.talk_target = None
                if s.spoke:
                    return True
                if s.message_seen or s.scene() != scene:
                    return 'other speaker or event'
            return 'silent'

        if kind == 'look':
            r = s.walk(cells)
            if r is not True:
                s.settle()
                return r
            x, z = s.me().cell
            m = s.ground()
            way = next((w for w, a, b in (('UP', 0, -1), ('LEFT', -1, 0),
                                         ('RIGHT', 1, 0), ('DOWN', 0, 1))
                        if m.in_bounds(x+a, z+b) and m.cell(x+a, z+b)['behavior'] == n), None)
            if not way:
                return False
            s.hold([way], 8)
            if s.busy() or s.scene() != scene:
                s.settle()
                return 'event'
            before = s.marks()
            s.press('A', .3)
            started = s.busy()
            s.settle()
            if started or s.message_seen or s.marks() != before or s.scene() != scene:
                return True
            return 'no response to examination'

        face = next((k >> 12 & 15 for k, sub, v in s.triggers()
                     if sub == n and k & 0x400), None)
        expected = expected_exit(s, scene, n) if kind == 'exit' else None
        s.walk_target = None
        r = s.walk(cells)
        if r is False:
            s.settle()
            return False
        if r == 'event':
            on_target = s.walk_target in cells
            actor = s.me() if s.scene() == scene and s.field() else None
            entered = actor and actor.cell in cells
            s.settle()
            if on_target and kind == 'exit' and s.scene() != scene:
                return verify_exit(s, expected)
            if on_target and entered and kind == 'step':
                return True
            return 'event'
        if r is not True or s.scene() != scene or not s.me() or s.me().cell not in cells:
            return 'target tile not reached'

        # Observe the requested tile frame by frame. Never walk on to a
        # neighbouring trigger and credit it to this one.
        target = s.me().cell
        ways = ['UP', 'DOWN', 'LEFT', 'RIGHT']
        if face is not None:
            ways = [['RIGHT', 'DOWN', 'LEFT', 'UP'][((face + 2) // 4) % 4]]
        for way in ways:
            for _ in range(6):
                s.hold([way], 1)
                actor = s.me() if s.scene() == scene and s.field() else None
                if not actor or actor.cell != target:
                    s.settle()
                    return 'left target before trigger was confirmed'
                if s.busy():
                    s.settle()
                    if kind == 'step':
                        return True
                    if s.scene() != scene:
                        return verify_exit(s, expected)
                    return 'exit did not change scene'
        s.settle()
        return 'no confirmed response on target tile'
    def explore(s, done, limit=600, avoid=(), say=None):
        """try things, the least tried first, until done(s) holds; limit in things tried"""
        s.settle()
        for i in range(limit):
            if done(s): return True
            m = s.ground(); q = s.me(); prev = s.paths(m, q.cell, s.blocked()); T = [t for t in s.things(m, prev) if (s.scene(), t[0], t[1]) not in avoid]; now = hash(s.marks()); sc = s.scene()
            if not T:
                wait = getattr(s, 'wait_', 0); s.wait_ = wait+1
                if wait < 4: s.advance(2); s.settle(); continue
                s.shot('nothing-to-do'); raise Stuck(f'{sc}: nothing can be reached from {q.cell}')
            s.wait_ = 0; key = lambda t: (sc, t[0], t[1]); s.tried = getattr(s, 'tried', {})
            rank = lambda t: (s.tried.get((*key(t), now), 0), {'step': 0, 'talk': 1, 'look': 2, 'exit': 3}[t[0]], s.tried.get(key(t), 0), min(abs(c[0]-q.cell[0])+abs(c[1]-q.cell[1]) for c in t[2]))
            if now not in s.known: s.known.add(now); s.since = 0
            s.since += 1
            if s.since > 90: s.shot('stuck'); raise Stuck(f'{sc}: ninety things tried and the story does not move; here there is '+', '.join(f'{t[0]} {t[1]}' for t in T))
            t = min(T, key=rank); s.tried[(*key(t), now)] = s.tried.get((*key(t), now), 0)+1; s.tried[key(t)] = s.tried.get(key(t), 0)+1
            old = s.marks(); r = s.do(t); new = s.marks(); fl = [k*8+b for k in range(len(old)) for b in range(8) if (old[k] ^ new[k]) >> b & 1 and k*8+b > 0x120]
            if t[0] == 'step' and r is True and s.scene() == sc and not fl and s.me() and s.me().cell in t[2]: s.through.add((sc, t[1]))      # nothing holds him there: it can be walked across
            line = f'{t[0]} {t[1]}'+('' if s.scene() == sc else ' -> '+s.scene())+(' flags '+' '.join(NAMES.get(f, hex(f))+('' if new[f >> 3] >> (f & 7) & 1 else ' off') for f in fl[:6]) if fl else '')+('' if r is True else f' ({r})'); s.note(line); say and say(s.log_[-1])
        s.shot('no-end'); raise Stuck(f'{s.scene()}: {limit} things tried and still not done')
NAMES = {v: k for k, v in play.FLAGS.items() if v > 0x120}
def core_rows():
    if not hasattr(core_rows, 'r'): import viewer; core_rows.r = viewer.Project(str(play.ROOT)).rows
    return core_rows.r
sys.path.insert(0, str(play.ROOT/'tools/qa/map_graphics'))
