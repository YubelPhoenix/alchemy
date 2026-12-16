#!/usr/bin/env python3
"""Frame-by-frame capture of an enemy's battle motion in mGBA.

    python3 battle_motion_capture.py --rom diag.gba --elf diag.elf \
        --appdir squashfs-root --out evidence/aja --rounds 8 --label aja

Runs the diagnostic ROM (-DASHFALL_DIAG_BATTLE, which fights one formation
again and again with Isaac, Garet, Ivan and Mia), has all four party members
Defend each round, and steps the emulator one game frame at a time through
everything that happens after the commands are entered: a breakpoint on
Oam_BuildBuffer, which WaitFrames calls once a frame. At each stop it reads
(never writes) the enemy's and the party's actors, poses, shown frames and
HP and the battle camera, and grabs the screen.

Writes, per enemy action: a real-time GIF (every second frame), a contact
sheet of every frame numbered by game frame, and a JSON trace of every frame
with derived measurements (approach length and speed, stop distance,
overshoot, height, contact frame, return, rear frames, party sprite
integrity). The battle entry is captured the same way. The image shown at a
stop is the previous frame's render (the screen lags the state by one frame).

Struct offsets come from the headers (clang --target=arm-none-eabi, checked
against the headers' STATIC_ASSERTs) and are verified at run time against
the enemy's anchor before anything is measured.

Evidence class: DIAGNOSTIC NATIVE GAMEPLAY (diagnostic ROM).
"""
import argparse, json, math, struct, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ashfall_devkit/runner'))
from qt_driver import Session, Gdb  # noqa: E402

DEFEND_LABEL = [None]           # the command name box showing Defend (learned on the first row)
HEADLESS = False                # --backend headless: libmgba 0.10.5, one `run 1` per game frame

# struct offsets (games/tbs/include; see the module docstring)
WORK_OBJECTS = 116          # BattleWork.objects
OBJECT_SIZE = 44            # sizeof(struct BattleObject)
OBJ_ACTOR, OBJ_ANCHOR_X, OBJ_ANCHOR_Z = 0, 12, 16
ACT_FACING, ACT_X, ACT_Y, ACT_Z, ACT_SPRITE = 6, 8, 12, 16, 80
SPR_LASTNO, SPR_ENTRIES = 36, 40
ANIM_ID, ANIM_STEP, ANIM_FRAME, ANIM_BASE = 0, 21, 22, 23
CAM_YAW = 0x36
UNIT_SIZE, SAVE_UNITS = 0x14c, 0x2c0
ENEMY_PLACE = 8
MENU_PIXEL = (185, 153)
COMMAND_DEFEND = 5
RAM = ((0x02000000, 0x02040000), (0x03000000, 0x03008000))


def symbols(elf):
    out = subprocess.run(['arm-none-eabi-nm', elf], capture_output=True, text=True, check=True).stdout
    t = {}
    for line in out.splitlines():
        p = line.split()
        if len(p) == 3: t[p[2]] = int(p[0], 16)
    return t


def in_ram(a, n=4):
    return any(lo <= a and a + n <= hi for lo, hi in RAM)


class Stepper:
    def __init__(self, g: Gdb, addr):
        self.g, self.addr, self.armed = g, addr & ~1, False
        self.g.s.settimeout(20)

    def arm(self):
        self.g.halt()
        if not self.armed:
            r = self.g._cmd(f'Z0,{self.addr:x},2')
            if r != 'OK': raise IOError(f'breakpoint refused: {r}')
            self.armed = True

    def disarm(self):
        self.g.halt()
        if self.armed:
            self.g._cmd(f'z0,{self.addr:x},2'); self.armed = False
        self.g.resume()

    def step(self):
        """Run to the next frame's breakpoint; returns halted."""
        self.g.s.sendall(b'$c#63'); self.g._running = True
        for _ in range(8):
            body = self.g._packet()
            if Gdb._stop_reply(body):
                self.g._running = False; return
        raise IOError('no stop after continue')


class FrameStepper:
    """Headless: the core stops at the end of every frame by itself, so a step is one frame."""
    def __init__(self, session): self.s = session
    def arm(self): pass
    def disarm(self): pass
    def step(self): self.s.run(1)


def pause(s, seconds):
    """Wall clock with Qt; game time headless."""
    if HEADLESS: s.advance(seconds)
    else: time.sleep(seconds)


class Reader:
    def __init__(self, g, sym):
        self.g, self.sym = g, sym

    def u32(self, a): return struct.unpack('<I', self.g.read(a, 4))[0]

    def actor(self, obj):
        raw = self.g.read(obj, OBJECT_SIZE)
        actor, = struct.unpack_from('<I', raw, OBJ_ACTOR)
        ax, az = struct.unpack_from('<ii', raw, OBJ_ANCHOR_X)
        if not in_ram(actor, 84): return None
        a = self.g.read(actor, 84)
        facing, = struct.unpack_from('<H', a, ACT_FACING)
        x, y, z = struct.unpack_from('<iii', a, ACT_X)
        spr, = struct.unpack_from('<I', a, ACT_SPRITE)
        pose = frame = base = step = anim = None
        if in_ram(spr, 44):
            s = self.g.read(spr, 44)
            pose = s[SPR_LASTNO]
            e0, = struct.unpack_from('<I', s, SPR_ENTRIES)
            if in_ram(e0, 24):
                e = self.g.read(e0, 24)
                anim = struct.unpack_from('<h', e, ANIM_ID)[0] & 0xfff
                step, frame, base = e[ANIM_STEP], e[ANIM_FRAME], e[ANIM_BASE]
        return dict(x=x / 65536, y=y / 65536, z=z / 65536, ax=ax / 65536, az=az / 65536, facing=facing,
                    pose=pose, frame=frame, base=base, step=step, anim=anim)

    def state(self):
        work = self.u32(self.sym['gBattleWork'])
        if not in_ram(work, 0x200): return None
        objects = work + WORK_OBJECTS
        party_ids = [v for v in struct.unpack('<7h', self.g.read(work + 0x58, 14))]
        party_ids = party_ids[:party_ids.index(0xff)] if 0xff in party_ids else []
        if not party_ids or any(not 0 <= p <= 7 for p in party_ids): return None
        enemy = self.actor(objects + ENEMY_PLACE * OBJECT_SIZE)
        if enemy is None: return None
        party = []
        for p in party_ids:
            a = self.actor(objects + p * OBJECT_SIZE) or {}
            hp = struct.unpack('<h', self.g.read(self.sym['gSaveBlock'] + SAVE_UNITS + p * UNIT_SIZE + 0x38, 2))[0]
            party.append(dict(unit=p, hp=hp, **a))
        cam = self.u32(self.sym['gBattleCamera'])
        yaw = struct.unpack('<H', self.g.read(cam + CAM_YAW, 2))[0] if in_ram(cam, 0x4c) else None
        frame = self.u32(self.sym['gFrameCount']) if 'gFrameCount' in self.sym else None
        return dict(f=frame, yaw=yaw, enemy=enemy, party=party)


def menu_up(img):
    px = img.getpixel(MENU_PIXEL)[:3]
    return px[0] < 60 and px[1] > 80 and px[2] > 120


def label(img):
    """The text inside the command name box ("Attack", ...). Inside the box only: the selected icon to its
    left pulses, so a crop that touches it differs from frame to frame."""
    return img.convert('RGB').crop((184, 141, 236, 153)).tobytes()


def same_label(a, b):
    """Equal but for a few pixels (at most 2% of the text box differ)."""
    if a is None or b is None or len(a) != len(b): return False
    diff = sum(1 for i in range(0, len(a), 3) if a[i:i + 3] != b[i:i + 3])
    return diff <= len(a) // 3 // 50


def portrait(img):
    return tuple(img.getpixel((x, 140))[:3] for x in (4, 10, 16, 22))


def defend_all(s, log, shots=None):
    """At the round's first menu: Fight, then Defend for each member."""
    if HEADLESS:
        # Defend is always the last icon, but the row's length varies (Summon only while a Djinni is on
        # standby, Djinn only when enough are set) and the row remembers its last choice, so no fixed count of
        # presses is right. On the battle's first row the cursor is on Attack: one LEFT wraps to Defend, and the
        # name box's picture there becomes the Defend template; later rows press LEFT until the name box shows it.
        s.press('A', 1.0)
        for member in range(4):
            presses = 0
            if DEFEND_LABEL[0] is None:
                s.press('LEFT', 0.4); presses = 1
                DEFEND_LABEL[0] = label(s.frame())
            else:
                while not same_label(label(s.frame()), DEFEND_LABEL[0]):
                    if presses >= 7:
                        if shots is not None: s.frame(shots / f'member{member}-lost.png')
                        raise SystemExit(f'member {member}: the name box never showed Defend; see {shots}')
                    s.press('LEFT', 0.4); presses += 1
            if shots is not None: s.frame(shots / f'member{member}-defend.png')
            s.press('A', 1.0)
            log.append(f'member {member}: Defend after {presses} LEFT')
        return
    s.press('A', 0.9)
    for member in range(4):
        start = portrait(s.frame())
        for _ in range(COMMAND_DEFEND): s.press('RIGHT', 0.3)
        s.press('A', 0.9)
        for _ in range(4):
            img = s.frame()
            if portrait(img) != start or not menu_up(img): break
            s.press('A', 0.7)
        log.append(f'member {member}: defend')


def wait_menu(s, log, what, limit=90):
    """Free-running: press A for any waiting message until the command menu."""
    t0, presses = (s.frames / 60 if HEADLESS else time.time()), 0
    while True:
        pause(s, 0.6)
        if menu_up(s.frame()): return
        if (s.frames / 60 if HEADLESS else time.time()) - t0 > limit: raise SystemExit(f'{what}: no command menu after {limit}s')
        s.press('A', 0.4); presses += 1
        log.append(f'{what}: A for a message ({presses})')


def busy(st):
    e = st['enemy']
    away = abs(e['x'] - e['ax']) > 0.25 or abs(e['z'] - e['az']) > 0.25 or e['y'] < -0.25
    return away or e['pose'] not in (1, None) or any(p.get('pose') == 5 for p in st['party'])


def segments(trace, gap=24, pad=12):
    idx = [i for i, t in enumerate(trace) if busy(t)]
    spans = []
    for i in idx:
        if spans and i - spans[-1][1] <= gap: spans[-1][1] = i
        else: spans.append([i, i])
    return [(max(0, a - pad), min(len(trace) - 1, b + pad)) for a, b in spans]


def measure(trace):
    """Derived numbers for one action span (pixels, game frames)."""
    e = [t['enemy'] for t in trace]
    ax, az = e[0]['ax'], e[0]['az']
    dist = [math.hypot(v['x'] - ax, v['z'] - az) for v in e]
    moving = [i for i in range(1, len(e)) if math.hypot(e[i]['x'] - e[i - 1]['x'], e[i]['z'] - e[i - 1]['z']) > 0.05]
    out = dict(frames=len(trace), first_game_frame=trace[0]['f'])
    if moving:
        far = max(range(len(e)), key=lambda i: dist[i])
        leave = moving[0] - 1
        arrive = next((i for i in range(leave + 1, far + 1) if dist[i] >= dist[far] - 0.5), far)
        back = next((i for i in range(far, len(e)) if dist[i] < 0.5), None)
        speeds = [math.hypot(e[i]['x'] - e[i - 1]['x'], e[i]['z'] - e[i - 1]['z']) for i in range(leave + 1, arrive + 1)]
        out.update(leave=leave, arrive=arrive, approach_frames=arrive - leave, approach_px=round(dist[far], 1),
                   peak_speed=round(max(speeds or [0]), 2), stop=dict(x=round(e[far]['x'], 1), z=round(e[far]['z'], 1)),
                   max_lift=round(-min(v['y'] for v in e), 1),
                   y_at_stop=round(-e[arrive]['y'], 1), returned_at=back,
                   return_frames=(back - far) if back is not None else None)
        # target: the first party member hit (pose 5), else the nearest at the stop
        hit = next(((i, j) for i, t in enumerate(trace) for j, p in enumerate(t['party']) if p.get('pose') == 5), None)
        tgt = hit[1] if hit else min(range(len(trace[far]['party'])), key=lambda j: math.hypot(
            trace[far]['party'][j].get('x', 1e9) - e[far]['x'], trace[far]['party'][j].get('z', 1e9) - e[far]['z']))
        p = trace[far]['party'][tgt]
        ta = math.hypot(p['x'] - ax, p['z'] - az)
        out.update(target_unit=p['unit'], stop_to_target_px=round(math.hypot(p['x'] - e[far]['x'], p['z'] - e[far]['z']), 1),
                   anchor_to_target_px=round(ta, 1), overshoot=dist[far] > ta,
                   travelled_fraction=round(dist[far] / ta, 3) if ta else None)
        if hit:
            out.update(contact=hit[0], contact_after_arrive=hit[0] - arrive,
                       frame_at_contact=e[hit[0]]['frame'], pose_at_contact=e[hit[0]]['pose'])
        # The walk back: from the first frame she leaves the stop (the strike itself is held at the stop).
        home = next((i for i in range(far, len(e)) if dist[i] < dist[far] - 0.5), far)
        ret = e[home:back] if back is not None else e[home:]
        out['return_poses'] = sorted({(v['pose'], v['frame']) for v in ret if v['pose'] is not None})
    else:
        hit = next((i for i, t in enumerate(trace) for p in t['party'] if p.get('pose') == 5), None)
        out.update(stationary=True, contact=hit)
    out['poses'] = [[i, v['pose'], v['frame'], v['base']] for i, v in enumerate(e)
                    if i == 0 or (v['pose'], v['frame']) != (e[i - 1]['pose'], e[i - 1]['frame'])]
    out['rear_frames'] = [i for i, v in enumerate(e) if v['frame'] == 5 and v['anim'] == 493]
    out['final'] = dict(pose=e[-1]['pose'], frame=e[-1]['frame'], at_anchor=dist[-1] < 0.5)
    bad = {}
    for t in trace:
        for p in t['party']:
            # frame 255 with a sprite anim is a pose held past its last frame (the damage pose under a long
            # message), and the sprite is still drawn: pass-398 capture, Ivan under Barrage. Missing is no anim.
            if p.get('anim') is None or p.get('frame') is None:
                bad.setdefault(p['unit'], 0); bad[p['unit']] += 1
    out['party_frames_missing'] = bad
    return out


def sheet(images, labels, path, cols=10, w=120, h=80):
    """Every frame at half size, labelled with its index, game frame, pose,
    shown frame and height."""
    from PIL import Image, ImageDraw
    rows = (len(images) + cols - 1) // cols
    out = Image.new('RGB', (cols * w, rows * (h + 11)), (20, 20, 20))
    d = ImageDraw.Draw(out)
    for k, (im, lab) in enumerate(zip(images, labels)):
        x, y = (k % cols) * w, (k // cols) * (h + 11)
        out.paste(im.convert('RGB').resize((w, h)), (x, y + 11)); d.text((x + 1, y), lab, fill=(255, 255, 0))
    out.save(path, optimize=True)


def keyframes(images, m, path):
    """Full-size strip of the moments the measurements name."""
    from PIL import Image, ImageDraw
    keys = [(k, m.get(k)) for k in ('leave', 'arrive', 'contact', 'returned_at')]
    keys = [(k, i) for k, i in keys if isinstance(i, int) and 0 <= i < len(images)] + [('final', len(images) - 1)]
    out = Image.new('RGB', (len(keys) * 244, 176), (20, 20, 20))
    d = ImageDraw.Draw(out)
    for n, (k, i) in enumerate(keys):
        out.paste(images[i].convert('RGB'), (n * 244, 14)); d.text((n * 244 + 2, 1), f'{k} (frame {i})', fill=(255, 255, 0))
    out.save(path, optimize=True)


def write_span(out, name, trace, images):
    out.mkdir(parents=True, exist_ok=True)
    m = measure(trace)
    (out / f'{name}.json').write_text(json.dumps(dict(measure=m, trace=trace), indent=1))
    rt = images[::2]
    rt[0].save(out / f'{name}.gif', save_all=True, append_images=rt[1:], duration=33, loop=0, optimize=True)
    labels = []
    for i, t in enumerate(trace):
        e = t['enemy']
        labels.append(f"{i} p{e['pose']} fr{e['frame']} y{-e['y']:.0f}")
    sheet(images, labels, out / f'{name}-sheet.png')
    keyframes(images, m, out / f'{name}-keys.png')
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rom', required=True); ap.add_argument('--elf', required=True)
    ap.add_argument('--appdir'); ap.add_argument('--out', required=True)
    ap.add_argument('--backend', choices=('qt', 'headless'), default='qt')
    ap.add_argument('--rounds', type=int, default=8); ap.add_argument('--label', default='enemy')
    ap.add_argument('--max-round-frames', type=int, default=2400)
    ap.add_argument('--entry-frames', type=int, default=240)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    sym = symbols(a.elf)
    log, summary = [], dict(label=a.label, evidence='diagnostic native gameplay, frame-stepped', actions=[])
    global HEADLESS
    HEADLESS = a.backend == 'headless'
    if HEADLESS:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ashfall_devkit/runner/headless'))
        from headless_driver import HeadlessSession
        s = HeadlessSession(Path(a.rom), out / 'session')
        summary['evidence'] = 'diagnostic native gameplay, frame-stepped (headless libmgba 0.10.5, game time)'
    else:
        if not a.appdir: raise SystemExit('--appdir is required with the Qt backend')
        s = Session(Path(a.appdir), Path(a.rom), out / 'session', gdb=True, isolate=False, gdb_port=2345)
    s.start()
    try:
        g = s.gdb(); g.resume()
        st = FrameStepper(s) if HEADLESS else Stepper(g, sym['Oam_BuildBuffer']); rd = Reader(g, sym)
        # battle entry: step from the first battle frame to the first menu
        for _ in range(300):
            g.halt(); ok = rd.state(); g.resume()
            if ok: break
            pause(s, 0.2)
        else:
            raise SystemExit('the battle never started')
        st.arm()
        entry, eimg = [], []
        while len(entry) < a.entry_frames:
            st.step(); state = rd.state()
            if state is None: continue
            entry.append(state); eimg.append(s.frame())
        # Offsets: the enemy stands on its anchor and its sprite anim appears
        # within the entry window (it is allocated a few frames in).
        e0 = entry[0]['enemy']
        anims = {t['enemy']['anim'] for t in entry} - {None}
        summary['offsets_check'] = dict(anchor=(e0['ax'], e0['az']), position=(e0['x'], e0['z']), anims=sorted(anims))
        if abs(e0['x'] - e0['ax']) > 2 or abs(e0['z'] - e0['az']) > 2 or not anims:
            raise SystemExit(f'offset check failed: {summary["offsets_check"]}')
        m = write_span(out / 'entry', 'entry', entry, eimg)
        summary['entry'] = dict(frames=len(entry), poses=m['poses'], rear_frames=m['rear_frames'],
                                yaw=[entry[0]['yaw'], entry[-1]['yaw']],
                                party_frames_missing=m['party_frames_missing'])
        st.disarm()
        for rnd in range(a.rounds):
            wait_menu(s, log, f'round {rnd + 1}')
            shots = out / f'inputs-round{rnd + 1:02d}'; shots.mkdir(exist_ok=True)
            defend_all(s, log, shots if HEADLESS else None)
            st.arm()
            trace, imgs, quiet, still, prev, held, estill, eprev = [], [], 0, 0, None, 0, 0, None
            for n in range(a.max_round_frames):
                st.step(); state = rd.state()
                if state is None: continue
                img = s.frame(); trace.append(state); imgs.append(img)
                # Probe (pass 398): the stretch after the strike, every 60 frames, and the frame the menu returns.
                if HEADLESS and ((n % 60 == 0 and n >= 240) or (rnd == 0 and n % 20 == 0)):
                    probe = out / f'probe-round{rnd + 1:02d}'; probe.mkdir(exist_ok=True); img.save(probe / f'f{n:05d}.png')
                if n > 30 and menu_up(img) and not held:
                    if HEADLESS: img.save(out / f'probe-round{rnd + 1:02d}-menu-f{n:05d}.png')
                    break
                quiet = 0 if busy(state) else quiet + 1
                # Nothing at all changes (a message waits for A while the enemy holds a pose): same picture of
                # the enemy and party for 240 frames.
                sig = json.dumps([state['enemy'], [(p.get('x'), p.get('z'), p.get('pose'), p.get('frame')) for p in state['party']]], sort_keys=True)
                if HEADLESS and prev is not None and sig != prev and n >= 240 and len(log) < 400:
                    a_, b_ = json.loads(prev), json.loads(sig)
                    log.append(f'round {rnd + 1}: frame {n} changed: ' + ('enemy ' + json.dumps({k: b_[0][k] for k in b_[0] if a_[0].get(k) != b_[0][k]}) if a_[0] != b_[0] else 'party ' + json.dumps(b_[1])))
                still = still + 1 if sig == prev else 0; prev = sig
                # The enemy alone frozen (the party's idle frames keep changing, so `still` never fills while a
                # damage message waits under a held strike pose).
                esig = json.dumps(state['enemy'], sort_keys=True)
                estill = estill + 1 if esig == eprev else 0; eprev = esig
                if HEADLESS and held:                           # keep recording while A is down
                    held -= 1
                    if held == 0: s._cmd('keys 0')
                elif quiet > 300 or (HEADLESS and (still > 240 or estill > 90)):  # a message waiting for A
                    if HEADLESS:
                        # Hold A for 8 frames through the stepper, so every frame after it (the enemy's walk
                        # back to its spot happens here) is traced; s.press would run them unrecorded.
                        # 8 frames was not enough: the waiting damage message only took A held through a
                        # longer window (the press that worked was the one left down past the loop's end).
                        s._cmd('keys 1'); held = 40
                    else:
                        st.disarm(); s.press('A', 0.5); st.arm()
                    quiet = still = estill = 0
                    log.append(f'round {rnd + 1}: A for a waiting message at frame {n}')
            if HEADLESS and held: s._cmd('keys 0')
            st.disarm()
            for k, (lo, hi) in enumerate(segments(trace)):
                name = f'round{rnd + 1:02d}-action{k + 1}'
                m = write_span(out / name, name, trace[lo:hi + 1], imgs[lo:hi + 1])
                summary['actions'].append(dict(name=name, **m))
                print(name, json.dumps(m), flush=True)
            (out / 'summary.json').write_text(json.dumps(summary, indent=1))
    finally:
        summary['inputs'] = log
        (out / 'summary.json').write_text(json.dumps(summary, indent=1))
        s.stop()


if __name__ == '__main__':
    main()
