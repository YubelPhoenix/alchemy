#!/usr/bin/env python3
"""Watches a scene from start to finish, as the player sees it, and lists what looks wrong. (The author, 24 December 2026, of Aja and the captain: "event forge failed".)
    scenewatch.py list                      the scenes in scenes.json
    scenewatch.py run [NAME ...] [--out DIR]   play them (all without a name); --out saves a sheet of stills for each; exit 1 when anything is found
What it finds:
  overlap   two people standing in the same spot
  crowded   two people drawn half over each other for seven seconds or more
  climbs    somebody rising onto a wall or a roof in one step
  in wall   somebody standing on, or walking over, a square nobody can stand on
  covered   the message box lying over the one who speaks
  away      the speaker turned away from everybody near, or somebody near turned away from the speaker and from everyone else in the talk
  left up   a box or a face still on the screen after the scene
  no end    field control has not been observed by the final sample (not proof of a permanent softlock)
A scene may excuse a finding with "allow": {"overlap": ["26 27"], "away": [26], ...} and a reason in "why".
judge() works on plain samples, so its own tests need no game."""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; SCENES = HERE/'scenes.json'
STEP = 12                                            # game frames between two looks
FEET = 96                                            # a person at the camera's z has the feet on this line of the screen
turn = lambda a, b: abs((a-b+0x8000 & 0xffff)-0x8000)*360/65536
def bearing(a, b): return int(math.atan2(b['z']-a['z'], b['x']-a['x'])/math.tau*65536) & 0xffff
def in_camera(p, camera):
    """Conservative field-screen bounds; a missing camera must not hide findings."""
    if camera is None:
        return True
    x = p['x']-camera[0]+120
    y = p['z']-p['y']-camera[1]+FEET
    # Include edge sprites and their heads. This is only a visual pair filter,
    # not a terrain or movement waiver.
    return -16 <= x <= 256 and -16 <= y <= 200

def judge(samples, allow=None):
    """samples: [{t, busy, windows, box, speaker, camera, people: [{id, x, y, z, facing, seen, wall}]}]; returns [(kind, t, text)], one line for each thing"""
    allow = allow or {}; found = {}; runs = {}; prev = {}; far = {}; start = {}; talks = set()
    def say(kind, key, t, text):
        if key not in map(str, allow.get(kind, ())): found.setdefault((kind, key), (kind, t, text))
    for s in samples:
        now = {p['id']: p for p in s['people'] if p['seen']}
        still = {i for i, p in now.items() if i in prev and abs(prev[i]['x']-p['x'])+abs(prev[i]['z']-p['z']) < .5}
        for i, p in now.items():
            o = start.setdefault(i, (p['x'], p['z']))
            if abs(o[0]-p['x'])+abs(o[1]-p['z']) > 8: far[i] = True
        if s['busy']:
            if s['box']: talks.add(s['speaker'])
            visible_still = {i for i in still if in_camera(now[i], s['camera'])}
            live = [i for i in visible_still if far.get(i) or i < 8]; on = set(); close = set()
            for i in live:
                for j in visible_still:
                    a, b = now[i], now[j]
                    if i == j or (j in live and j < i): continue
                    if abs(a['x']-b['x']) < 11 and abs(a['z']-b['z']) < 8 and abs(a['y']-b['y']) < 12 and not (i < 8 and j < 8 and a['x'] == b['x'] and a['z'] == b['z']): on.add(f'{min(i, j)} {max(i, j)}')
            for a in visible_still:
                for b in visible_still:
                    p, q = now[a], now[b]
                    if 0 < a < b and (b < 8 or a < 8 or far.get(a) or far.get(b) or a in talks or b in talks) and abs(p['x']-q['x']) <= 16 and abs(p['z']-q['z']) <= 8 and abs(p['y']-q['y']) < 12 and not (b < 8 and p['x'] == q['x'] and p['z'] == q['z']): close.add((a, b))
            for k in close:
                k = ('c', *k); runs[k] = runs.get(k, 0)+1
                if runs[k] >= 35: say('crowded', f'{k[1]} {k[2]}', s['t'], f'people {k[1]} and {k[2]} are drawn half over each other for seven seconds')
            for k in [k for k in runs if isinstance(k, tuple) and k[0] == 'c' and k[1:] not in close]:
                runs[k] = 0
            for i, p in now.items():
                if i in prev and not p.get('climbs') and not prev[i].get('climbs') and p['y']-prev[i]['y'] > 12 and abs(p['x']-prev[i]['x'])+abs(p['z']-prev[i]['z']) > 2: say('climbs', str(i), s['t'], f'person {i} rises {p["y"]-prev[i]["y"]:.0f} in one step, at ({p["x"]:.0f}, {p["z"]:.0f})')
            for k in on:
                runs[k] = runs.get(k, 0)+1
                if runs[k] >= 4: say('overlap', k, s['t'], f'people {k.replace(" ", " and ")} stand in the same spot')
            for k in [k for k in runs if isinstance(k, str) and k not in on]: runs[k] = 0
            for i, p in now.items():
                if not far.get(i) or not p['wall'] or p.get('climbs'): runs[('w', i)] = 0; continue
                runs[('w', i)] = runs.get(('w', i), 0)+1
                if runs[('w', i)] >= 3: say('in wall', str(i), s['t'], f'person {i} is on a square nobody can stand on, at ({p["x"]:.0f}, {p["z"]:.0f})')
            if s['box'] and s['speaker'] in now and s['camera']:
                p = now[s['speaker']]; x = p['x']-s['camera'][0]+120; y = p['z']-p['y']-s['camera'][1]+FEET; l, t, r, b = s['box']
                w = max(0, min(r, x+8)-max(l, x-8)); h = max(0, min(b, y)-max(t, y-24))
                if w*h > .5*16*24: say('covered', str(p['id']), s['t'], f'the box covers person {p["id"]}, who is speaking')
                near = [q for i, q in now.items() if i != p['id'] and 8 < math.hypot(q['x']-p['x'], q['z']-p['z']) < 88 and i in still]
                if near and p['id'] in still and min(turn(p['facing'], bearing(p, q)) for q in near) > 100: k = ('a', p['id']); runs[k] = runs.get(k, 0)+1; runs[k] >= 4 and say('away', str(p['id']), s['t'], f'person {p["id"]} speaks with the back to everybody')
                else: runs[('a', p['id'])] = 0
                for q in [q for q in near if q['id'] < 8 or far.get(q['id'])]:
                    k = ('b', q['id'], p['id'])
                    if q['id'] < 8 and turn(q['facing'], bearing(q, p)) > 125 and not any(o in talks and o != q['id'] and turn(q['facing'], bearing(q, w)) < 60 and math.hypot(q['x']-w['x'], q['z']-w['z']) < 88 for o, w in now.items()): runs[k] = runs.get(k, 0)+1; runs[k] >= 8 and say('away', str(q['id']), s['t'], f'person {q["id"]} has the back to person {p["id"]}, who is speaking')
                    else: runs[k] = 0
        else:
            for k in list(runs):
                if isinstance(k, str) or isinstance(k, tuple) and k[0] == 'c':
                    runs[k] = 0
        prev = now
    # A field transition is not evidence of player control: the destination
    # may still be busy. Battle sequences are an intentional separate exit;
    # spec-specific transition and progression checks remain independent.
    tail = samples[-3:]
    if samples and samples[-1]['busy'] and not samples[-1].get('scene', '').startswith('sequence '):
        last = samples[-1]
        say('no end', 'end', last['t'],
            f'field control not observed by final sample (scene={last.get("scene")}, windows={last["windows"]}); investigate input, timeout or event wait')
    elif len(tail) == 3 and all(not s['busy'] and s['windows'] and s['scene'] == tail[-1]['scene'] for s in tail):
        say('left up', 'window', tail[-1]['t'], 'a box or a face remains on the screen across the final three idle samples')
    return sorted(found.values(), key=lambda f: f[1])
def look(g, t):
    people = []
    for p in g.people():
        x, z = p.cell; c = g.cell(x, z) if 0 <= x < 128 and 0 <= z < 128 else b'\0\0\xff\0'
        people.append(dict(id=p.id, x=p.x, y=p.y, z=p.z, facing=p.facing, seen=p.seen and not getattr(p, 'transparent', False) and p.scale > .1 and p.x > 0 and p.z > 0, wall=c[2] == 255, climbs=253 in (c[2], g.cell(x, z+1)[2] if z < 127 else 0, g.cell(x, z-1)[2] if 0 < z < 128 else 0)))
    return dict(t=round(t, 1), scene=g.scene(), busy=bool(g.busy()), windows=g.windows(), box=g.box(), speaker=g.speaker(), camera=g.camera(), people=people)
def check_completion(spec, game, tail):
    missing = [flag for flag in spec.get('expect_on', ()) if not game.flag(flag)]
    if missing: raise RuntimeError(f'{spec["scene"]}: completion flags not set: {", ".join(missing)}')
    if spec.get('expect_exit') and not tail['scene'].startswith('sequence '):
        raise RuntimeError(f'{spec["scene"]}: expected battle transition not observed')
def sarah_return_flags(spec):
    if not spec.get('sarah_return'):
        return ()
    allowed = {'FLAG_DARK_SARAH_PENDING', 'FLAG_DARK_SARAH_STAGE_BIT0', 'FLAG_DARK_SARAH_STAGE_BIT1'}
    if not spec.get('fresh') or spec.get('result') != 1 or spec.get('entrance') != 93 or 'FLAG_DARK_SARAH_PENDING' not in spec.get('on', ()):
        raise ValueError('Sarah return requires a fresh explicit victory at entrance 93')
    return tuple(f for f in spec['on'] if f in allowed)

def await_input_ready(game, scene, max_frames=600):
    # Step triggers need input after the map, player and transition are ready.
    # Do not send blind movement during a fresh arrival's loading frames.
    for _ in range(max_frames):
        p = game.person(0) if game.scene() == scene else None
        if p and p.seen and p.x > 0 and p.z > 0 and not game.busy():
            return
        game.run(1)
    raise RuntimeError(f'{scene}: no player control before diagnostic input')

def reject_field_menu(game, spec, frames=None, t=0):
    """A field-menu open is not a talk event. Preserve the frame and stop."""
    if spec.get("talk_target") is not None and game.flag("FLAG_MENU_OPEN"):
        if frames is not None:
            frames.append((t, game.frame().copy()))
        raise RuntimeError(f'{spec["scene"]}: diagnostic talk missed; field menu opened (not an event timeout)')


def talk_alignment(game, spec):
    """Read live geometry; the distance cap is a diagnostic constraint,
    not a claim about the engine's talk radius."""
    cfg = spec["talk_target"]
    slot, key, within = cfg["slot"], cfg["key"], cfg["within"]
    delta, facing = {"UP": ((0, -1), 0xc000), "DOWN": ((0, 1), 0x4000),
                     "LEFT": ((-1, 0), 0x8000), "RIGHT": ((1, 0), 0)}[key]
    if not isinstance(slot, int) or not 8 <= slot < 64 or not 0 < within <= 16:
        raise ValueError("invalid diagnostic talk target/distance cap")
    p, a = game.person(0), game.person(slot)
    if not p or not a or game.scene() != spec["scene"]:
        raise RuntimeError(f'{spec["scene"]}: diagnostic talk actor {slot} unavailable')
    dx, dz = a.x-p.x, a.z-p.z
    along = dx*delta[0]+dz*delta[1]
    across = abs(dx*delta[1]-dz*delta[0])
    distance = math.hypot(dx, dz)
    ready = (0 < along and across <= 2 and abs(a.y-p.y) <= 8
             and distance <= within and p.facing == facing)
    return p, a, distance, ready


def approach_talk_target(game, spec, frames=None):
    """Move normally toward the declared actor until both distance and
    facing are appropriate. Do not demand that the player overlap a solid actor.
    The actual talk hit still requires native dialogue and completion evidence.
    Invisible Babi occupies an actor slot even when he is not drawn.
    """
    cfg = spec["talk_target"]
    slot, key = cfg["slot"], cfg["key"]
    for i in range(37):
        reject_field_menu(game, spec, frames)
        p, a, distance, ready = talk_alignment(game, spec)
        if i and ready:
            print(f"Talk target {slot}: leader ({p.x:.2f},{p.z:.2f}), actor ({a.x:.2f},{a.z:.2f}), distance {distance:.2f}, facing {p.facing:#06x}, frames {i}")
            return
        if i == 36 or game.busy():
            if frames is not None:
                frames.append((0, game.frame().copy()))
            raise RuntimeError(f'{spec["scene"]}: diagnostic target approach not verified (actor {slot}, distance {distance:.2f}, facing {p.facing:#06x}, busy {game.busy()})')
        game.hold([key], 1)


def play(spec, frames=None, limit=240):
    """start one scene and sample it to its end: talk on whenever a box has been up long enough to look at"""
    from play import Game, sp
    after = (lambda b: sp.sb_put(b, 'sequenceResult', spec['result'])) if 'result' in spec else None      # a scene after a fight: how many were beaten
    extra = {}
    restore = sarah_return_flags(spec)
    if restore: extra['sarah_return_flags'] = restore
    g = Game(spec['scene'], spec['entrance'], spec['at'], on=spec.get('on', ()), off=[0x160, *spec.get('off', ())], party=spec.get('party', (0, 1, 2, 3)), edit=after, fresh=spec.get('fresh', False), **extra); out = []
    try:
        if not spec.get('fresh'): g.advance(1)
        if spec.get('wait_ready') and spec.get('keys'): await_input_ready(g, spec['scene'])
        out.append(look(g, 0))
        if spec.get("talk_target") is not None:
            approach_talk_target(g, spec, frames)
        for k, n in spec.get('keys', ()):
            reject_field_menu(g, spec, frames)
            if k == 'A' and spec.get("talk_target") is not None:
                p, a, distance, ready = talk_alignment(g, spec)
                print(f"Talk input: distance {distance:.2f}, facing {p.facing:#06x}, ready {ready}")
                if not ready or g.busy():
                    if frames is not None:
                        frames.append((0, g.frame().copy()))
                    raise RuntimeError(f'{spec["scene"]}: diagnostic talk alignment lost before A')
            g.press('A', .3) if k == 'A' else g.advance(n) if k == 'wait' else g.hold([k], n)
            reject_field_menu(g, spec, frames)
        up = calm = 0; began = g.busy()
        for i in range(int(spec.get('limit', limit)*60/STEP)):
            reject_field_menu(g, spec, frames, i*STEP/60)
            s = look(g, i*STEP/60); out.append(s); began = began or s['busy']
            if frames is not None: frames.append((s['t'], g.frame().copy()))
            up = up+1 if s['box'] or s['windows'] else 0; calm = 0 if s['busy'] else calm+1
            if began and calm > 12 or not began and i > 25 or s['scene'] != spec['scene']: break
            if s['busy'] and up and up % 5 == 4: g.hold(['A'], 4); g.run(STEP-4)
            elif s['busy'] and not up and i % 40 == 39: g.hold(['A'], 4); g.run(STEP-4)
            else: g.run(STEP)
        if not began: raise RuntimeError(f'{spec["scene"]}: the scene did not start')
        check_completion(spec, g, out[-1])
    finally: g.stop()
    return out
def sheet(frames, path):
    import numpy as np
    from PIL import Image, ImageDraw
    keep = []; last = None
    for t, m in frames:
        a = np.asarray(m.resize((60, 40))).astype(int)
        if last is None or np.abs(a-last).mean() > 2: keep.append((t, m)); last = a
    keep = keep[::max(1, len(keep)//48+1)]; c = Image.new('RGB', (240*8, 160*max(1, -(-len(keep)//8)))); d = ImageDraw.Draw(c)
    for i, (t, m) in enumerate(keep): c.paste(m, (i % 8*240, i//8*160)); d.text((i % 8*240+3, i//8*160+2), f'{t}', fill=(255, 40, 40))
    c.save(path)
def main(a):
    specs = json.loads(SCENES.read_text())
    if a[:1] == ['list']: print('\n'.join(f'{k:32s} {v["about"]}' for k, v in specs.items())); return 0
    a = a[1:]; out = None
    if '--out' in a: i = a.index('--out'); out = Path(a[i+1]); out.mkdir(parents=True, exist_ok=True); del a[i:i+2]
    bad = 0
    for n in a or specs:
        frames = [] if out else None
        try: found = judge(play(specs[n], frames), specs[n].get('allow'))
        except Exception as e: found = [('not played', 0, str(e))]
        if frames: sheet(frames, out/f'{n}.png')
        print(f'{n}: '+('nothing wrong' if not found else f'{len(found)} found')); [print(f'   {k:9s} at {t:5.1f} s  {x}') for k, t, x in found]; bad |= bool(found)
    return bad
if __name__ == '__main__': sys.path.insert(0, str(HERE)); sys.exit(main(sys.argv[1:]))


