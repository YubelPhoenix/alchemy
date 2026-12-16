#!/usr/bin/env python3
"""Ashfall automated emulator scenario runner (host tool; evidence = diagnostic-emulator).
  ashfall_runner.py SCENARIO.json [--rom ROM] [--elf ELF] [--appimage DIR] [--out DIR] [--base-save SAV]

A scenario has TWO clearly separated parts, and the report labels them separately:
  start  : "diagnostic" (a patched save: scene/entrance/position/flags/coins/injury - NEVER natural progression) or "natural" (new game from the title screen).
  steps  : ordinary controller inputs (press/hold/walk_to/until) + read-only memory assertions (expect). Nothing in steps writes game memory.
Step types (one key per step object):
  {"press":"A","hold":0.12,"wait":0.6,"times":1}      {"wait":2.0}                 {"shot":"name"}      {"note":"text"}
  {"walk_to":[x,z],"tol":10,"budget":60,"expect_scene":"SceneId_X"?}               greedy ordinary-key walker toward pixel x,z
  {"until":{...conditions...},"press":"A","max":12,"wait":0.7}                      press until the conditions hold (bounded, fails otherwise)
  {"expect":{...conditions...},"label":"..."}                                       assertion (fails the run, keeps a screenshot)
  {"save_game":true}   not implemented: native save goes through the game's own menu with press steps, then reload = {"reload":true} (power-cycle, Continue)
Conditions: voice_sound:int (active English field message, first native blip ID, not audible playback), scene:"SceneId_X"|int, coins:int|{"min":a,"max":b}, hp:"max"|int, pp:"max"|int, flags:{"0xa6a":1}, x/z:{"min":..,"max":..}, near:[x,z,tol]
Exit 0 only if every assertion holds. Report: DIR/report.json + screenshots."""
import argparse, hashlib, json, os, struct, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import qt_driver as q
import save_patch as sp
from checkpoint import capture_files, validate_files
from battle_readback import read_battle_snapshot

HP_OFF = 0x2c0 + 0x34      # gSaveBlock: leader unit stats hpMax,ppMax,hp,pp (s16 x4) -- same layout the diagnostic refuge script used
class Fail(Exception): pass


def validate_replay_route(route, scenario, identity):
    """Reject truncated or reordered controller evidence before starting an emulator."""
    def require(ok, message):
        if not ok: raise Fail('invalid replay route: ' + message)
    require(isinstance(route, dict) and route.get('version') == 1, 'version')
    require(route.get('scenario_sha256') == identity.get('scenario_sha256'), 'scenario identity')
    start = dict(scenario['start']); start.setdefault('mode', 'diagnostic')
    require(route.get('start') == start, 'start contract')
    sessions, boundaries = route.get('sessions'), route.get('boundaries')
    steps = scenario['steps']
    require(isinstance(sessions, list) and bool(sessions), 'missing sessions')
    require(isinstance(boundaries, list) and len(boundaries) == len(steps), 'incomplete step boundaries')
    require(all(isinstance(x, dict) for x in sessions + boundaries), 'malformed records')
    require(len(sessions) == 1 + sum('reload' in st for st in steps), 'session count')
    for i, sess in enumerate(sessions):
        frames, timeline = sess.get('frames'), sess.get('timeline')
        require(type(frames) is int and frames >= 0 and isinstance(timeline, list), 'session frame range')
        require('save_sha256' in sess, 'missing start save identity')
        require(i == 0 or bool(sess['save_sha256']), 'missing reload save identity')
        last = -1
        for event in timeline:
            require(isinstance(event, list) and len(event) == 2, 'invalid input event')
            at, mask = event
            require(type(at) is int and 0 <= at <= frames and last <= at and type(mask) is int and 0 <= mask <= 0x3ff, 'invalid input frame or key mask')
            last = at
    session, last = 0, -1
    for i, (step, b) in enumerate(zip(steps, boundaries)):
        if 'reload' in step: session += 1; last = -1
        require(type(b.get('index')) is int and b['index'] == i and b.get('session') == session, 'step order or session mismatch')
        frame = b.get('frame')
        require(type(frame) is int and 0 <= frame <= sessions[session]['frames'] and last <= frame, 'step frame out of order or range')
        require(isinstance(b.get('state'), dict) and all(k in b['state'] for k in Run.REPLAY_KEYS), 'missing state readback')
        if 'visual_sha256' in b:
            h = b['visual_sha256']
            require('shot' in step and isinstance(h,str) and len(h)==64 and all(c in '0123456789abcdef' for c in h), 'invalid visual checkpoint')
        last = frame


def visual_fingerprint(path):
    """Decoded RGB, not PNG metadata; native GBA resolution only."""
    from visual_pixels import decode_png, pixel_hash
    try:
        return pixel_hash(decode_png(Path(path).read_bytes(), 'native_frame'))
    except (OSError, ValueError) as exc:
        raise Fail(str(exc)) from exc


def active_field_voice(g, symbols, field_work):
    """Native international WindowWork.voiceSound during a live field message.

    FieldWork.messageWindow (+0x1f8) is assigned only AFTER typing completes.
    While text prints, use WindowWork.printers (0x620, 3 x 0x28) and require
    a live window belonging to that same WindowWork (0x500, 8 x 0x24).
    All offsets are pinned by window.h and tbs_edition.h. The caller must
    hold the CPU halted. This verifies selected metadata, not audio output.
    """
    def pointer(address):
        return int.from_bytes(g.read(address, 4), 'little')
    def ewram(address, length):
        return 0x02000000 <= address and address + length <= 0x02040000
    if not ewram(field_work, 0x1fc) or 'gWindowWork' not in symbols:
        return None
    work = pointer(symbols['gWindowWork'])
    if not ewram(work, 0x12fc):
        return None
    windows = {work + 0x500 + i * 0x24 for i in range(8)}
    def live(window):
        if window not in windows:
            return False
        flags = int.from_bytes(g.read(window + 22, 2), 'little')
        duration = int.from_bytes(g.read(window + 26, 2), 'little', signed=True)
        return flags != 0 or duration != 0
    message = pointer(field_work + 0x1f8)
    if not live(message) and not any(live(pointer(work + 0x620 + i*0x28)) for i in range(3)):
        return None
    return int.from_bytes(g.read(work + 0x12f4, 2), 'little')


def inventory_quantity(entries, item_id):
    """Native packed inventory: low 9 bits ID, upper five quantity minus one."""
    if not 1 <= item_id <= 0x1ff:
        raise ValueError('invalid item id')
    return sum((entry >> 11) + 1 for entry in entries if entry & 0x1ff == item_id)


def nm(elf, tool="nm"):
    t = {}
    for l in subprocess.check_output([str(tool), str(elf)], text=True).splitlines():
        p = l.split()
        if len(p) == 3: t[p[2]] = int(p[0], 16)
    return t

class Run:
    def __init__(s, sc, rom, elf, app, out, base, backend='qt', *, nm_tool='nm', host=None):
        s.sc, s.rom, s.elf, s.app, s.out, s.base = sc, Path(rom), Path(elf), Path(app), Path(out), Path(base); s.out.mkdir(parents=True, exist_ok=True)
        s.backend = backend
        s.host = host
        s.sym = nm(elf, nm_tool)
        rom_data = s.rom.read_bytes()
        s.voice_layout_en = rom_data[0xac:0xb0] == b'AGSE'
        s.rep = dict(scenario=sc.get('name'), rom_sha256=hashlib.sha256(rom_data).hexdigest(),
            elf_sha256=hashlib.sha256(s.elf.read_bytes()).hexdigest(),
            scenario_sha256=hashlib.sha256(json.dumps(sc, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
            runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), start=None, steps=[], ok=False, evidence=dict(
            start='', inputs='ordinary controller key presses (X11 XTest) into mGBA', reads='read-only memory reads via the GDB stub (diagnostic-emulator)', hardware='NOT hardware'))
    def scene_id(s, v): return v if isinstance(v, int) else s.sym[v]
    # ---- start -------------------------------------------------------------------------------------------------
    def make_save(s):
        st = s.sc['start']
        if st.get('mode') == 'checkpoint':
            if set(st) != {'mode', 'manifest'}: raise Fail('checkpoint start only accepts mode and manifest')
            if (s.out / 'session0').exists(): raise Fail('checkpoint start requires fresh output directory')
            s.checkpoint = validate_files(Path(st['manifest']), s.rep['rom_sha256'], s.rep['elf_sha256'])
            s.save = s.checkpoint['save_path']
            s.rep['start'] = dict(st)
            s.rep['evidence']['start'] = 'mGBA savestate resume; prior segment provenance recorded, not independently natural'
            s.rep['checkpoint_parent'] = s.checkpoint['manifest']
            return
        if st.get('mode', 'diagnostic') in ('natural', 'existing-save'):
            # Explicit, unpatched start modes: blank cartridge or byte-exact copy.
            allowed = {'mode', 'scene', 'boot_inputs', 'boot_wait', 'boot_hold'}
            if set(st) - allowed: raise Fail(f'unpatched start cannot patch {sorted(set(st)-allowed)}')
            if (s.out / 'session0').exists(): raise Fail('unpatched start requires a fresh output directory')
            if 'scene' not in st or not isinstance(st.get('boot_inputs'), list) or not st['boot_inputs']:
                raise Fail('natural start needs an expected scene and explicit boot_inputs')
            if len(st['boot_inputs']) > 120 or any(k not in q.KEYS for k in st['boot_inputs']):
                raise Fail('natural boot_inputs must contain 1–120 ordinary controller keys')
            s.rep['start'] = dict(st)
            if st['mode'] == 'natural':
                s.save = None
                s.rep['evidence']['start'] = 'natural new game from blank cartridge (no supplied save or patched state)'
            else:
                data = s.base.read_bytes()
                s.save = s.out / 'unmodified-copy.sav'
                if s.save.resolve() == s.base.resolve(): raise Fail('save copy cannot overwrite its source')
                s.save.write_bytes(data)
                s.rep['source_save_sha256'] = hashlib.sha256(data).hexdigest()
                s.rep['evidence']['start'] = 'existing save, byte-exact copy, no restamping or state patches; provenance not established as natural'
            return
        if st.get('mode', 'diagnostic') != 'diagnostic': raise Fail('unknown start mode')
        sav = sp.Sav(s.base.read_bytes()); b = sav.buffer(0)
        for k, v in [('sceneId', s.scene_id(st['scene'])), ('entrance', st.get('entrance', 1)), ('x', st['xz'][0] << 16), ('y', 0), ('z', st['xz'][1] << 16), ('layer', st.get('layer', 0))]: sp.sb_put(b, k, v)
        for n in st.get('flags', []): sp.flag_put(b, int(str(n), 0), 1)
        for n in st.get('clear', []): sp.flag_put(b, int(str(n), 0), 0)
        snap = sp.bidx(s.sym['gActorSnapshot'] - 0x02000000); b[snap:snap + 32] = b'\xff' * 32            # party spawns at the saved x/z, not at a stale snapshot
        sb = sp.SAVEBLOCK_OFF
        if 'coins' in st: b[sb + 16:sb + 20] = int(st['coins']).to_bytes(4, 'little')
        # Diagnostic fixtures only: assign a native L/R Psynergy shortcut.
        for key, off in [('shortcut_l', 0x220), ('shortcut_r', 0x222)]:
            if key in st:
                val=int(str(st[key]),0)
                if not 0 <= val < 0x4000: raise ValueError('invalid diagnostic Psynergy shortcut')
                struct.pack_into('<H', b, sb+off, val)
        if st.get('clear_inventory'):             # diagnostic only; True retains legacy leader-only semantics
            for u in range(8 if st['clear_inventory'] == 'party' else 1):
                for k in range(15): struct.pack_into('<H', b, sb + 0x2c0 + 0x14c * u + 0xd8 + 2 * k, 0)
        if st.get('fill_inventory'):              # diagnostic: fill the leader's 15 inventory slots (struct Unit.inventory at +0xd8) so the bag is full
            # "party": all eight characters (struct Unit, 0x14c bytes each), so PartyInventory_HasSpace is 0 for any party.
            for u in range(8 if st['fill_inventory'] == 'party' else 1):
                for k in range(15): struct.pack_into('<H', b, sb + 0x2c0 + 0x14c * u + 0xd8 + 2 * k, 0xb4)
        if 'injure' in st:
            i = st['injure']; u = sb + 0x2c0; struct.pack_into('<hh', b, u + 0x14, i.get('gauge_hp', 0x1800), i.get('gauge_pp', 0x1000)); struct.pack_into('<hh', b, u + 0x38, i['hp'], i['pp'])
        stamp = sp.rom_build_stamp(s.rom.read_bytes(), s.sym['Resource_BuildStamp'])
        old_stamp = sp.stamp_diagnostic_buffer(b, stamp)
        s.rep['diagnostic_build_stamp'] = dict(previous=hex(old_stamp), target=hex(stamp), scope='generated fixture only')
        sav.store(0, b); s.save = s.out / 'diagnostic.sav'; s.save.write_bytes(sav.d)
        s.rep['start'] = dict(mode='diagnostic', **{k: v for k, v in st.items() if k != 'mode'}); s.rep['evidence']['start'] = 'DIAGNOSTIC patched save (scene/position/flags/coins/injury/shortcut) - NOT natural progression'
    # ---- state -------------------------------------------------------------------------------------------------
    def state(s, flag_ids=()):
        g = s.g; g.halt()
        try:
            sb = s.sym['gSaveBlock']; fw = int.from_bytes(g.read(s.sym['gFieldWork'], 4), 'little'); p = int.from_bytes(g.read(fw + 20, 4), 'little') if 0x02000000 <= fw < 0x02040000 else 0
            # One read covers facing and all three coordinates (actor.h).
            if 0x02000000 <= p and p + 20 <= 0x02040000:
                facing, x, y, z = struct.unpack('<Hiii', g.read(p + 6, 14))
            else:
                facing, x, y, z = None, 0, 0, 0
            hpm, ppm, hp, pp = struct.unpack('<4h', g.read(sb + HP_OFF, 8))
            # The scene loop sets work->talk = actor_id | 0x1000 and retains
            # it until Scene_TalkToActor returns. FieldWork static asserts pin 0x178.
            talk = int.from_bytes(g.read(fw + 0x178, 2), 'little') if 0x02000000 <= fw < 0x02040000 else 0
            flags = s.read_flags_halted(flag_ids) if flag_ids else {}
            # SaveBlock.sceneId/entrance at 0x1c0/0x1c2, sequenceResult
            # at 0x236 (between pendingDjinni and encounterSteps).
            scene, entrance = struct.unpack('<Hh', g.read(sb + 0x1c0, 4))
            sequence_result = struct.unpack('<h', g.read(sb + 0x236, 2))[0]
            message_voice = active_field_voice(g, s.sym, fw) if s.voice_layout_en else None
            return dict(flags=flags, scene=scene, entrance=entrance, sequence_result=sequence_result, frame=int.from_bytes(g.read(s.sym['gFrameCount'], 4), 'little') if 'gFrameCount' in s.sym else None, x=x / 65536, y=y / 65536, z=z / 65536, facing=facing, coins=int.from_bytes(g.read(sb + 16, 4), 'little'), hpMax=hpm, ppMax=ppm, hp=hp, pp=pp, talk_actor=talk & 0xfff if talk & 0x1000 else None, voice_sound=message_voice if talk & 0x1000 else None, scripted_voice_sound=message_voice if not talk & 0x1000 and scene != 510 else None, _flag=lambda n: s.flag(n))
        finally: g.resume()
    def altmiller_rock_state(s):
        """Three read-only puzzle bytes, valid only in Draught scene."""
        s.g.halt()
        try:
            scene = int.from_bytes(s.g.read(s.sym['gSaveBlock'] + 448, 2), 'little')
            if scene != s.scene_id('SceneId_AltmillerCaveDraught'):
                raise Fail('rock state requested outside Altmiller Draught')
            rounds, phase, chosen = s.g.read(s.sym['gSceneLocalState'], 3)
            if rounds > 3 or phase not in (0, 1, 2, 99) or chosen >= 5:
                raise Fail(f'invalid native rock state: {(rounds, phase, chosen)}')
            return dict(rounds=rounds, phase=phase, chosen=chosen)
        finally: s.g.resume()
    def actor_position(s, actor_id):
        """Return a live actor's coordinates or None for a null slot; reject corrupt pointers."""
        if not 0 <= actor_id < 66: raise Fail('actor ID outside FieldWork.actors')
        s.g.halt()
        try:
            fw = int.from_bytes(s.g.read(s.sym['gFieldWork'], 4), 'little')
            if not 0x02000000 <= fw <= 0x02040000 - 0x11c: raise Fail('invalid FieldWork pointer')
            ptr = int.from_bytes(s.g.read(fw + 0x14 + 4 * actor_id, 4), 'little')
            if ptr == 0: return None
            if not 0x02000000 <= ptr <= 0x02040000 - 20: raise Fail(f'actor {actor_id} pointer invalid')
            x, _, z = struct.unpack('<iii', s.g.read(ptr + 8, 12))
            return [x / 65536, z / 65536]
        finally: s.g.resume()
    def actor_facing(s, actor_id):
        """Read the 16-bit native Actor.facing at offset 6; never write RAM."""
        if not 0 <= actor_id < 66: raise Fail('actor ID outside FieldWork.actors')
        s.g.halt()
        try:
            fw = int.from_bytes(s.g.read(s.sym['gFieldWork'], 4), 'little')
            if not 0x02000000 <= fw <= 0x02040000 - 0x11c: raise Fail('invalid FieldWork pointer')
            ptr = int.from_bytes(s.g.read(fw + 0x14 + 4 * actor_id, 4), 'little')
            if not 0x02000000 <= ptr <= 0x02040000 - 20: raise Fail(f'actor {actor_id} absent or pointer invalid')
            return int.from_bytes(s.g.read(ptr + 6, 2), 'little')
        finally: s.g.resume()
    def actor_xz(s, actor_id):
        actual = s.actor_position(actor_id)
        if actual is None: raise Fail(f'actor {actor_id} absent')
        return actual
    def actor_collision_flags(s, actor_id):
        """Read Actor.collisionFlags (offset 89) without changing game RAM."""
        if not 0 <= actor_id < 66: raise Fail('actor ID outside FieldWork.actors')
        s.g.halt()
        try:
            fw = int.from_bytes(s.g.read(s.sym['gFieldWork'], 4), 'little')
            if not 0x02000000 <= fw <= 0x02040000 - 0x11c: raise Fail('invalid FieldWork pointer')
            ptr = int.from_bytes(s.g.read(fw + 0x14 + 4 * actor_id, 4), 'little')
            if not 0x02000000 <= ptr <= 0x02040000 - 90: raise Fail(f'actor {actor_id} pointer invalid')
            return s.g.read(ptr + 89, 1)[0]
        finally: s.g.resume()
    def actor_y(s, actor_id):
        """Read Actor.y (16.16 fixed-point) without changing game RAM."""
        if not 0 <= actor_id < 66: raise Fail('actor ID outside FieldWork.actors')
        s.g.halt()
        try:
            fw = int.from_bytes(s.g.read(s.sym['gFieldWork'], 4), 'little')
            if not 0x02000000 <= fw <= 0x02040000 - 0x11c: raise Fail('invalid FieldWork pointer')
            ptr = int.from_bytes(s.g.read(fw + 0x14 + 4 * actor_id, 4), 'little')
            if not 0x02000000 <= ptr <= 0x02040000 - 16: raise Fail(f'actor {actor_id} pointer invalid')
            return int.from_bytes(s.g.read(ptr + 12, 4), 'little', signed=True) / 65536
        finally: s.g.resume()
    def read_flags_halted(s, ids):
        """Coalesce adjacent flag bytes; caller keeps the CPU halted."""
        ids = sorted(set(ids))
        if any(not 0 <= n <= 0xfff for n in ids):
            raise Fail('persistent flag outside 0..4095')
        offsets = sorted({n >> 3 for n in ids})
        cache = {}
        while offsets:
            first = last = offsets.pop(0)
            while offsets and offsets[0] == last + 1:
                last = offsets.pop(0)
            data = s.g.read(s.sym['gGameFlagBytes'] + first, last - first + 1)
            cache.update((first + i, value) for i, value in enumerate(data))
        return {hex(n): (cache[n >> 3] >> (n & 7)) & 1 for n in ids}
    def flag(s, n):
        s.g.halt()
        try: return s.read_flags_halted([n])[hex(n)]
        finally: s.g.resume()
    def item_count(s, item_id):
        # SaveBlock.units +0x2c0, Unit size 0x14c and inventory +0xd8,
        # pinned by save_block.h and battle_unit.h. Sum all eight units,
        # including reserves, so moving a reward to another unit cannot hide it.
        s.g.halt()
        try:
            sb = s.sym['gSaveBlock']
            return sum(inventory_quantity(struct.unpack('<15H', s.g.read(sb + 0x2c0 + unit * 0x14c + 0xd8, 30)), item_id) for unit in range(8))
        finally: s.g.resume()
    def dialogue_open(s):
        """Open = an event is running (FLAG_FIELD_HANDLING_REQUESTS 0x104, set by Event_Start / cleared by Event_End) OR the message window is open."""
        ev = s.flag(0x104); s.dlg_raw = dict(event_flag=ev)
        return bool(ev) or s.window_open()
    def window_open(s):
        """gFieldWork.messageWindow (+0x1f8) -> struct Window flags (+22) / duration (+26). Closed = pointer null/outside EWRAM, or flags==0 and duration==0
        (Window_IsClosed). A stale non-null pointer with flags==duration==0 therefore reads as closed."""
        g = s.g; g.halt()
        try:
            fw = int.from_bytes(g.read(s.sym['gFieldWork'], 4), 'little'); s.dlg_raw = dict(s.dlg_raw, gFieldWork=hex(fw))
            if not 0x02000000 <= fw < 0x02040000: return False
            w = int.from_bytes(g.read(fw + 0x1f8, 4), 'little'); s.dlg_raw['messageWindow'] = hex(w)
            if not 0x02000000 <= w < 0x02040000: return False
            fl, du = struct.unpack('<Hh', g.read(w + 22, 2) + g.read(w + 26, 2)); s.dlg_raw.update(flags=fl, duration=du); return not (fl == 0 and du == 0)
        finally: g.resume()
    def snap(s, flag_ids=()):
        st = s.state(flag_ids); return {k: v for k, v in st.items() if not k.startswith('_')}
    def observe(s, conditions):
        ids = [int(str(n), 0) for n in conditions.get('flags', {})]
        return s.snap(ids) if ids else s.snap()
    def check(s, c, st=None):
        st = st if st is not None else s.observe(c); bad = []
        for k, v in c.items():
            if k == 'scene':
                if st['scene'] != s.scene_id(v): bad.append(f'scene {st["scene"]} != {v}({s.scene_id(v)})')
            elif k in ('entrance', 'sequence_result'):
                if st.get(k) != v: bad.append(f'{k}={st.get(k)} != {v}')
            elif k in ('coins', 'x', 'z'):
                a = st[k]
                lo, hi = (v['min'], v['max']) if isinstance(v, dict) else (v, v)
                if not (lo <= a <= hi if hi is not None else a >= lo): bad.append(f'{k}={a} not in [{lo},{hi}]')
            elif k in ('hp', 'pp'):
                want = st[k + 'Max'] if v == 'max' else v
                if st[k] != want: bad.append(f'{k}={st[k]} != {want}')
            elif k == 'altmiller_rock_state':
                actual = s.altmiller_rock_state()
                for field, want in v.items():
                    if field not in actual: raise Fail(f'unknown rock field {field}')
                    if actual[field] != want: bad.append(f'rock {field}={actual[field]} != {want}')
            elif k == 'flags':
                for n, want in v.items():
                    key = hex(int(str(n), 0))
                    actual = st.get('flags', {}).get(key)
                    if actual is None: actual = s.flag(int(str(n), 0))
                    if actual != int(want): bad.append(f'flag {n} != {want}')
            elif k == 'actor_facing':
                for actor_id, want in v.items():
                    if not isinstance(want, int) or not 0 <= want <= 65535: raise Fail('actor_facing requires a native 16-bit angle')
                    actual = s.actor_facing(int(actor_id))
                    if actual != want: bad.append(f'actor {actor_id} facing {actual} != {want}')
            elif k == 'actor_xz':
                for actor_id, want in v.items():
                    actual = s.actor_xz(int(actor_id))
                    if actual != want: bad.append(f'actor {actor_id} position {actual} != {want}')
            elif k == 'actor_collision_flags':
                for actor_id, want in v.items():
                    actual = s.actor_collision_flags(int(actor_id))
                    if actual != int(want): bad.append(f'actor {actor_id} collision flags {actual:#04x} != {int(want):#04x}')
            elif k == 'actor_y':
                for actor_id, want in v.items():
                    actual = s.actor_y(int(actor_id))
                    if actual != float(want): bad.append(f'actor {actor_id} height {actual} != {float(want)}')
            elif k in ('actor_near', 'actor_present'):
                for actor_id, want in v.items():
                    actual = s.actor_position(int(actor_id))
                    if k == 'actor_present':
                        if not isinstance(want, bool): raise Fail('actor_present requires a boolean')
                        if (actual is not None) != want: bad.append(f'actor {actor_id} presence != {want}')
                    else:
                        if len(want) != 3 or not 0 <= want[2] <= 16: raise Fail('actor_near requires [x,z,tolerance 0..16]')
                        if actual is None or any(abs(actual[i]-want[i]) > want[2] for i in (0,1)): bad.append(f'actor {actor_id} position {actual} not near {want}')
            elif k == 'item_count':
                for item, want in v.items():
                    actual = s.item_count(int(str(item), 0))
                    if actual != want: bad.append(f'item {item} quantity {actual} != {want}')
            elif k == 'coins_delta':
                base = getattr(s, 'coin_base', None)
                if base is None: raise Fail('coins_delta: no remember_coins baseline')
                if st['coins'] - base != v: bad.append(f'coins changed by {st["coins"] - base}, wanted {v}')
            elif k == 'item_delta':
                for item, want in v.items():
                    key = hex(int(str(item), 0)); base = getattr(s, 'item_base', {}).get(key)
                    if base is None: raise Fail(f'item_delta {item}: no remember_items baseline')
                    actual = s.item_count(int(key, 16)) - base
                    if actual != want: bad.append(f'item {item} changed by {actual}, wanted {want}')
            elif k == 'dialogue':
                if (s.dialogue_open()) != (v == 'open'): bad.append(f'dialogue is {"open" if s.dialogue_open() else "closed"}, wanted {v} raw={getattr(s, "dlg_raw", None)}')
            elif k == 'facing':
                if st.get('facing') != v: bad.append(f'leader facing {st.get("facing")} != {v}')
            elif k == 'voice_sound':
                if st.get('voice_sound') != v: bad.append(f'active field voice {st.get("voice_sound")} != {v}')
            elif k == 'scripted_voice_sound':
                if st.get('scripted_voice_sound') != v: bad.append(f'active scripted field voice {st.get("scripted_voice_sound")} != {v}')
            elif k == 'talk_actor':
                if st.get('talk_actor') != v: bad.append(f'talk actor {st.get("talk_actor")} != {v}')
            elif k == 'outside':   # pixel rectangle [x0, z0, x1, z1] the leader must not be inside
                if v[0] <= st['x'] < v[2] and v[1] <= st['z'] < v[3]: bad.append(f'pos ({st["x"]:.0f},{st["z"]:.0f}) inside {v}')
            elif k == 'near':
                if abs(st['x'] - v[0]) > v[2] or abs(st['z'] - v[1]) > v[2]: bad.append(f'pos ({st["x"]:.0f},{st["z"]:.0f}) not within {v[2]} of ({v[0]},{v[1]})')
            elif k == 'height':    # [min, max] pixels above ground 0: the leader's own height (raised ground lifts the actor)
                if not v[0] <= abs(st['y']) <= v[1]: bad.append(f'leader height {st["y"]:.1f} not in {v}')
            else: raise Fail(f'unknown condition {k}')
        return bad
    # ---- steps -------------------------------------------------------------------------------------------------
    def shot(s, name): p = s.out / f'{name}.png'; s.s.frame(str(p)); return p.name
    def walk(s, tx, tz, tol=10, budget=60, deadline=None, diagonal=False):
        stuck = 0; prev = None; s.trace = []; s.start_scene = s.snap()['scene']
        for _ in range(budget):
            if deadline is not None and time.monotonic() >= deadline: break
            st = s.snap(); x, z = st['x'], st['z']; dx, dz = tx - x, tz - z; s.trace.append((st['scene'], round(x), round(z)))
            if st['scene'] != s.start_scene: return st            # a scene change (door/exit) ends the walk
            if abs(dx) <= tol and abs(dz) <= tol: return st
            stuck = stuck + 1 if prev == (x, z) else 0; prev = (x, z)
            # On the world map, narrow valley and bridge approaches sometimes
            # require following a diagonal corridor. Keep the legacy
            # axis-first walker as the default; opt in per route waypoint.
            if diagonal and abs(dx) > tol and abs(dz) > tol:
                horizontal = 'LEFT' if dx < 0 else 'RIGHT'
                vertical = 'UP' if dz < 0 else 'DOWN'
                hold = min(0.6, min(abs(dx), abs(dz)) / 80)
                s.s.press_combo([horizontal, vertical], 0.2, hold=hold)
                continue
            order = ['dz', 'dx'] if abs(dz) >= abs(dx) else ['dx', 'dz']
            if stuck >= 2: order = order[::-1]
            if stuck >= 3:                      # wedged on a corner: sidestep on the other axis, then retry
                s.s.press(('UP', 'DOWN', 'LEFT', 'RIGHT')[stuck % 4], 0.2, hold=0.25); continue
            ax = order[0]
            if ax == 'dz' and abs(dz) > tol: s.s.press('UP' if dz < 0 else 'DOWN', 0.2, hold=min(0.6, abs(dz) / 80))
            elif ax == 'dx' and abs(dx) > tol: s.s.press('LEFT' if dx < 0 else 'RIGHT', 0.2, hold=min(0.6, abs(dx) / 80))
            elif abs(dx) > tol: s.s.press('LEFT' if dx < 0 else 'RIGHT', 0.2, hold=0.3)
            else: s.s.press('UP' if dz < 0 else 'DOWN', 0.2, hold=0.3)
        return s.snap()
    def native_flash_before(s):
        """Observe an existing flash image or a provably unallocated blank cartridge.

        mGBA's savedataClone reports zero bytes before the first flash access on
        some fresh cartridges. Never normalize a truncated or previously loaded
        save; record the raw observation separately from the erased baseline.
        """
        cartridge = s.s.work / 'qa.sav'
        size = s.s.sync_save() if hasattr(s.s, 'sync_save') else None
        raw = cartridge.read_bytes() if cartridge.exists() else None
        if size is not None and (raw is None or size != len(raw)):
            raise Fail('headless flash dump size mismatch')
        if raw is not None and len(raw) == 16 * sp.SECTOR:
            return raw, dict(kind='observed_flash', raw_bytes=len(raw), raw_sha256=hashlib.sha256(raw).hexdigest())
        prior = any('native_write' in step for step in s.rep['steps'])
        if (s.backend == 'headless' and size == 0 and raw == b'' and
                getattr(s.s, 'save', False) is None and not prior):
            return b'\xff' * (16 * sp.SECTOR), dict(kind='unallocated_blank_cartridge', raw_bytes=0,
                raw_sha256=hashlib.sha256(raw).hexdigest())
        if raw is None and size is None and not prior:
            return b'\xff' * (16 * sp.SECTOR), dict(kind='missing_cartridge_file', raw_bytes=None, raw_sha256=None)
        raise Fail('native save baseline is not an exact flash image or fresh unallocated cartridge')

    def step(s, i, st):
        rec = dict(i=i, step={k: v for k, v in st.items()})
        kind = next((k for k in ('until', 'walk_to', 'expect', 'free', 'fight', 'native_save', 'reload', 'press', 'shot', 'checkpoint', 'battle_checkpoint', 'remember_items', 'remember_coins', 'note', 'wait') if k in st), None)
        if kind == 'remember_items':   # read-only baseline for item_delta: the fixture's own stock need not be known
            s.item_base = {hex(int(str(n), 0)): s.item_count(int(str(n), 0)) for n in st['remember_items']}; rec['items'] = dict(s.item_base)
        elif kind == 'remember_coins':   # baseline for coins_delta: a battle's own coin reward is not the quest's to predict
            s.coin_base = s.snap()['coins']; rec['coins'] = s.coin_base
        elif kind == 'press':
            for _ in range(st.get('times', 1)): s.s.press(st['press'], st.get('wait', 0.5), hold=st.get('hold', 0.12))
        elif kind == 'wait': s.sleep(st['wait'])
        elif kind == 'shot': rec['file'] = s.shot(st['shot'])
        elif kind == 'checkpoint':
            name = st['checkpoint']
            conditions = st.get('conditions', {})
            if 'scene' not in conditions: raise Fail('checkpoint requires an explicit scene assertion')
            observed = s.observe(conditions); bad = s.check(conditions, observed)
            if bad: raise Fail(f'checkpoint prerequisites: {bad}')
            # Do not accept an old slot file if the hotkey failed.
            slot = s.s.work / 'qa.ss1'; slot.unlink(missing_ok=True)
            s.s.save_state(1)
            after = s.observe(conditions); bad = s.check(conditions, after)
            if bad: raise Fail(f'checkpoint postconditions: {bad}')
            rec['manifest'] = str(capture_files(s.out, name, slot, s.s.work / 'qa.sav', s.rep, conditions, after))
            rec['file'] = s.shot(name + '-checkpoint')
        elif kind == 'battle_checkpoint':
            rec['battle'] = read_battle_snapshot(s.g, s.sym)
            rec['file'] = s.shot(st['battle_checkpoint'])
            if not rec['battle']['active']:
                s.rep['steps'].append(rec); raise Fail('battle checkpoint outside initialized battle')
        elif kind == 'note': pass
        elif kind == 'walk_to':
            here = s.snap(); origin = here['scene']; trace = []; battles = []
            # Optional, bounded ordinary-input battle handling for earned routes.
            # Only resume after a victory returning to the ORIGINAL field scene.
            max_battles = st.get('max_random_battles', 0)
            if not isinstance(max_battles, int) or not 0 <= max_battles <= 20:
                raise Fail('max_random_battles must be an integer from 0 to 20')
            target_scene = s.scene_id(st['expect_scene']) if 'expect_scene' in st else origin
            pts = [tuple(st['walk_to'])]
            if st.get('map'):
                import pathing
                try: pts, n = pathing.route(st['map'], (here['x'], here['z']), st['walk_to'], st.get('layer', 0), st.get('avoid', ()), st.get('avoid_behaviors', ()))
                except ValueError as e: rec['file'] = s.shot(f'FAIL-{i}'); s.rep['steps'].append(rec); raise Fail(f'walk_to: {e}')
                rec['route'] = dict(cells=n, waypoints=[list(p) for p in pts])
            r = here
            problem = None
            for j, (wx, wz) in enumerate(pts):
                tol = st.get('tol', 10) if j == len(pts)-1 else 6
                while True:
                    r = s.walk(wx, wz, tol=tol, budget=st.get('budget', 60), diagonal=st.get('diagonal', False)); trace += s.trace
                    if r['scene'] != 510 or target_scene == 510 or len(battles) >= max_battles:
                        break
                    from battle_controller import BattleReader, fight as fight_battle
                    reader = BattleReader(s.g, s.sym)
                    for _ in range(24):
                        if reader.snapshot().get('active'): break
                        s.sleep(0.5)
                    else:
                        problem = 'walk_to: encounter never initialized'; break
                    folder = s.out / f'walk-{i}-battle-{len(battles)+1}'; folder.mkdir(exist_ok=True)
                    initial = reader.snapshot()
                    result = fight_battle(s.s, reader, folder, max_seconds=st.get('battle_max_seconds', 240), log=lambda *a: None)
                    s.sleep(2)
                    r = s.snap()
                    battle = {k: result.get(k) for k in ('ending', 'sequence_result', 'formation', 'seconds', 'game_seconds', 'return_scene')}
                    battle.update(initial=initial, final_field=r, screenshot_dir=folder.name)
                    battles.append(battle); rec['encounters'] = battles
                    # Preserve results even if a later waypoint fails.
                    (folder / 'battle.json').write_text(json.dumps(result, indent=2, default=str))
                    if result.get('ending') != 'victory' or r['scene'] != origin:
                        problem = f'walk_to: encounter ended {result.get("ending")} in scene {r["scene"]}, wanted victory in {origin}'; break
                if problem or r['scene'] != origin:
                    break  # never feed remaining map waypoints into another scene
                if abs(r['x'] - wx) > tol or abs(r['z'] - wz) > tol:
                    problem = f'walk_to did not reach ({wx},{wz}) within {tol}: ({r["x"]:.1f},{r["z"]:.1f})'; break
            s.trace = trace; rec['end'] = r; rec['trace'] = trace[::max(1, len(trace) // 40)]
            target_x, target_z = st['walk_to']; tol = st.get('tol', 10)
            if not problem and r['scene'] != target_scene:
                problem = f'walk_to ended in scene {r["scene"]}, wanted {target_scene}'
            elif not problem and target_scene == origin and (abs(r['x'] - target_x) > tol or abs(r['z'] - target_z) > tol):
                problem = f'walk_to did not reach ({target_x},{target_z}) within {tol}: ({r["x"]:.1f},{r["z"]:.1f})'
            if problem:
                rec['file'] = s.shot(f'FAIL-{i}'); rec['ok'] = False
                s.rep['steps'].append(rec); s.rep['trace'] = trace
                raise Fail(problem)
            rec['ok'] = True
        elif kind == 'until':
            for n in range(st.get('max', 12)):
                observed = s.observe(st['until'])
                bad = s.check(st['until'], observed)
                # Record bounded-loop progress, not just the previous step. An
                # externally interrupted loop must retain its last real observation.
                s.rep['loop_progress'] = dict(index=i, presses=n, state=observed, unmet=bad)
                s.write_report()
                if not bad: break
                if st.get('shots'): s.shot(f'until-{i}-{n}')
                s.s.press(st.get('press', 'A'), st.get('wait', 0.7), hold=st.get('hold', 0.12)); rec['presses'] = n + 1
            else:
                if s.check(st['until']): rec['file'] = s.shot(f'FAIL-{i}'); rec['state'] = s.snap(); s.rep['steps'].append(rec); raise Fail(f'until {st["until"]} not reached in {st.get("max", 12)} presses: {s.check(st["until"])}')
        elif kind == 'expect':
            rec['state'] = s.observe(st['expect']); bad = s.check(st['expect'], rec['state']); rec['ok'] = not bad
            if 'altmiller_rock_state' in st['expect']: rec['rock_state'] = s.altmiller_rock_state()
            if 'actor_xz' in st['expect']: rec['actor_xz'] = {a: s.actor_xz(int(a)) for a in st['expect']['actor_xz']}
            if 'actor_collision_flags' in st['expect']: rec['actor_collision_flags'] = {a: s.actor_collision_flags(int(a)) for a in st['expect']['actor_collision_flags']}
            if 'actor_y' in st['expect']: rec['actor_y'] = {a: s.actor_y(int(a)) for a in st['expect']['actor_y']}
            if 'actor_facing' in st['expect']: rec['actor_facing'] = {a: s.actor_facing(int(a)) for a in st['expect']['actor_facing']}
            for k in ('actor_near','actor_present'):
                if k in st['expect']: rec[k] = {a: s.actor_position(int(a)) for a in st['expect'][k]}
            if bad: rec['file'] = s.shot(f'FAIL-{i}'); rec['bad'] = bad; s.rep['steps'].append(rec); raise Fail(f'{st.get("label", "expect")}: {"; ".join(bad)}')
        elif kind == 'free':        # advance dialogue with A ONLY while the message window is open (never blind-press after control returns)
            if st.get('or_battle'): from battle_controller import BattleReader; reader = BattleReader(s.g, s.sym)
            for n in range(st.get('max', 20)):
                # "or_battle": the talk ends in a battle; stop pressing once it is running (the fight step takes over).
                if st.get('or_battle') and reader.snapshot().get('active'): rec['battle_started'] = True; break
                if not s.dialogue_open(): s.sleep(0.4)
                # FLAG_MENU_OPEN is set by the field scene manager for a menu,
                # not an NPC/examine message. A short directional input can
                # leave the leader facing the wrong way and open the menu.
                # Opt-in: preserve compatibility with historical scenarios.
                if st.get('reject_menu') and s.flag(0x106):
                    rec.update(ok=False, state=s.snap([0x106]), file=s.shot(f'FAIL-{i}'))
                    s.rep['steps'].append(rec)
                    raise Fail('field menu opened instead of expected dialogue')
                if not s.dialogue_open(): break
                if st.get('shots'): s.shot(f'free-{i}-{n:03}')
                # "pre": a key pressed first each time (RIGHT moves a Yes/No cursor to No and does nothing to plain text).
                if st.get('pre') and ('pre_at' not in st or n in st['pre_at']): s.s.press(st['pre'], 0.25, hold=0.08)
                s.s.press('A', st.get('wait', 0.7), hold=st.get('hold', 0.12)); rec['presses'] = n + 1
            else:
                # The last allowed input may have closed the window.
                if s.dialogue_open():
                    # Preserve the actual last native state, not the pre-loop state.
                    rec.update(ok=False, state=s.snap(), dialogue_raw=dict(getattr(s, 'dlg_raw', {})), file=s.shot(f'FAIL-{i}'))
                    s.rep['steps'].append(rec)
                    raise Fail('dialogue still open after max presses')
        elif kind == 'fight':   # the battle an event just requested: wait for it, fight it with Attack, let the return events run
            from battle_controller import BattleReader, fight as fight_battle
            f = st['fight'] if isinstance(st['fight'], dict) else {}; reader = BattleReader(s.g, s.sym)
            for _ in range(int(f.get('start_seconds', 12) / 0.5)):
                if reader.snapshot().get('active'): break
                s.sleep(0.5)
            else:
                rec['file'] = s.shot(f'FAIL-{i}'); s.rep['steps'].append(rec); raise Fail('fight: no battle started')
            r = fight_battle(s.s, reader, s.out, max_seconds=f.get('max_seconds', 300), log=lambda *a: None, plan=f.get('plan'))
            (s.out / f'fight-{i}.json').write_text(json.dumps(r, indent=2, default=str))
            rec['battle'] = {k: r.get(k) for k in ('ending', 'sequence_result', 'formation', 'seconds', 'game_seconds', 'result_before', 'return_scene')}
            s.sleep(f.get('settle', 6))
            if r.get('ending') != f.get('ending', 'victory'):
                rec['file'] = s.shot(f'FAIL-{i}'); s.rep['steps'].append(rec); raise Fail(f'fight ended {r.get("ending")}, wanted {f.get("ending", "victory")}')
        elif kind == 'native_save':   # the game's own route: START -> Pause menu -> Save your quest -> file 1 -> Yes -> "saved"
            cartridge = s.s.work / 'qa.sav'
            before, baseline = s.native_flash_before()
            for k, w in (('START', 1.5), ('A', 1.5), ('A', 2.0), ('LEFT', 0.6)): s.s.press(k, w)
            rec['file_prompt'] = s.shot(f'save-prompt-{i}'); s.s.press('A', 3.0); rec['file_saved'] = s.shot(f'save-done-{i}')
            # A blank cartridge's slot can save without an overwrite prompt.
            # Do not press A on the restored field and reopen the menu.
            if s.dialogue_open(): s.s.press('A', 2.5)
            if s.dialogue_open(): raise Fail('save message still open')
            s.sleep(1.0)
            dumped = s.s.sync_save() if hasattr(s.s, 'sync_save') else None
            after = cartridge.read_bytes()
            if dumped is not None and dumped != len(after): raise Fail('headless flash dump size mismatch after save')
            rec['native_write'] = sp.native_write_receipt(before, after)
            rec['native_write']['baseline'] = baseline
            sav = sp.Sav(after); b = sav.buffer(0)
            rec['saved_file'] = dict(scene=sp.sb_get(b, 'sceneId'), flags={n: sp.flag_get(b, int(str(n), 0)) for n in st['native_save'].get('flags', [])}, coins=int.from_bytes(b[sp.SAVEBLOCK_OFF + 16:sp.SAVEBLOCK_OFF + 20], 'little'))
            s.saved = s.out / f'native-save-{i}.sav'; s.saved.write_bytes(after); rec['native_write']['file'] = s.saved.name; s.rep['evidence']['save'] = 'NATIVE save through the game\'s own Pause menu; the cartridge file was read back'
        elif kind == 'reload':        # power-cycle with the natively written save and Continue with ordinary keys
            if not getattr(s, 'saved', None): raise Fail('reload needs a native_save step first')
            rec['input_save_sha256'] = hashlib.sha256(s.saved.read_bytes()).hexdigest()
            receipts = [step['native_write'] for step in s.rep['steps'] if 'native_write' in step]
            if not receipts or receipts[-1]['after_sha256'] != rec['input_save_sha256']:
                raise Fail('reload input differs from verified native Save output')
            s.s.stop(); s.start_session(s.saved); s.continue_game(); rec['state'] = s.snap()
            if st['reload'] != True and s.check(st['reload']): raise Fail(f'after reload: {s.check(st["reload"])}')
        else: raise Fail(f'unknown step {sorted(st)}')
        s.rep['steps'].append(rec)
    def sleep(s, seconds):
        """Qt: wall-clock time. Headless: game time (frames at 60 fps), so waits are exact and instant."""
        if s.backend == 'headless' and s.s is not None: s.s.advance(seconds)
        else: time.sleep(seconds)
    def focus(s):
        """No window manager in the Xvfb session: give the mGBA window keyboard focus (ctypes libX11, no python-xlib dependency)."""
        import ctypes
        x = s.s.x; L = x.x11; dpy = x.dpy; L.XDefaultRootWindow.restype = ctypes.c_ulong; L.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        root = L.XDefaultRootWindow(dpy); rr = ctypes.c_ulong(); pr = ctypes.c_ulong(); ch = ctypes.POINTER(ctypes.c_ulong)(); n = ctypes.c_uint()
        L.XQueryTree.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)), ctypes.POINTER(ctypes.c_uint)]
        L.XFetchName.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(ctypes.c_char_p)]; L.XSetInputFocus.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
        L.XQueryTree(dpy, root, ctypes.byref(rr), ctypes.byref(pr), ctypes.byref(ch), ctypes.byref(n))
        for i in range(n.value):
            nm_ = ctypes.c_char_p()
            if L.XFetchName(dpy, ch[i], ctypes.byref(nm_)) and nm_.value and nm_.value.startswith(b'mGBA'):
                L.XSetInputFocus(dpy, ch[i], 2, 0); L.XSync(dpy, 0); return nm_.value.decode()
        return None
    def boot(s):
        st = s.sc['start']
        if st.get('mode') == 'checkpoint':
            # Restore only the exact ROM/ELF-bound state validated in make_save.
            (s.s.work / 'qa.ss1').write_bytes(s.checkpoint['state_path'].read_bytes())
            s.s.load_state(1)
            conditions = s.checkpoint['manifest']['conditions']
            r = s.observe(conditions); bad = s.check(conditions, r)
            if bad: raise Fail(f'checkpoint restore mismatch: {bad}')
            s.rep['boot_state'] = r
            s.shot('checkpoint-restored'); s.write_report()
            return
        if st.get('mode', 'diagnostic') in ('natural', 'existing-save'):
            s.rep['boot_inputs'] = []
            s.shot('boot-title')
            for k in st['boot_inputs']:
                s.s.press(k, st.get('boot_wait', 0.65), hold=st.get('boot_hold', 0.18))
                s.rep['boot_inputs'].append(k)
                r = s.snap()
                s.rep['boot_state'] = r
                s.write_report()
                if r['scene'] == s.scene_id(st['scene']) and r['x'] > 0:
                    return
                if st['mode'] == 'existing-save' and r['scene'] not in (0, 1) and r['x'] > 0:
                    s.shot('unexpected-continue-location')
                    raise Fail(f'existing save continued in scene {r["scene"]}, expected {st["scene"]}')
            raise Fail(f'{st["mode"]} boot did not reach {st["scene"]}: {r}')
        want = s.scene_id(st['scene']); s.rep['boot_inputs'] = []
        for k in ('START', 'START') + ('A',) * 30:
            s.s.press(k, 0.4); r = s.snap(); s.rep['boot_inputs'].append(k)
            if r['scene'] == want and r['x'] > 0: break
        if not (r['scene'] == want and r['x'] > 0): raise Fail(f'boot did not reach {st["scene"]}: {r}')
        s.sleep(0.8); s.rep['boot_state'] = r
    def start_session(s, save):
        if s.backend == 'headless':
            from headless.headless_driver import HeadlessSession
            s.s = HeadlessSession(s.rom, s.out / f'session{getattr(s, "n", 0)}', save=save, host=getattr(s, 'host', None)); s.n = getattr(s, 'n', 0) + 1; s.s.start()
            s.sessions = getattr(s, 'sessions', []) + [dict(session=s.s, save_sha256=hashlib.sha256(Path(save).read_bytes()).hexdigest() if save else None)]
            s.g = s.s.gdb(); s.sleep(3.3); s.rep['focus'] = 'headless mgba_host (libmgba 0.10.5)'
            s.rep['evidence']['inputs'] = 'ordinary controller key presses through the core key register (headless libmgba 0.10.5), frame-exact game time'
            s.rep['evidence']['reads'] = 'read-only bus reads between frames (headless libmgba 0.10.5)'
            return
        s.s = q.Session(s.app, s.rom, s.out / f'session{getattr(s, "n", 0)}', gdb=True, save=save, isolate=os.environ.get("ASHFALL_SINGLE_SESSION") != "1", gdb_port=2345 if os.environ.get("ASHFALL_SINGLE_SESSION") == "1" else None); s.n = getattr(s, 'n', 0) + 1; s.s.start()
        s.sleep(2); s.g = s.s.gdb(); s.g.resume(); s.sleep(1.3); s.rep['focus'] = s.focus()
    def continue_game(s):
        for k in ('START', 'START') + ('A',) * 30:
            s.s.press(k, 0.4); r = s.snap(); s.rep.setdefault('boot_inputs', []).append(k)
            if r['scene'] not in (0, 1) and r['x'] > 0: break
        else: raise Fail('Continue did not reach a field scene')
        s.sleep(0.8)
    def write_report(s):
        """Keep the last completed step even if the outer process is killed."""
        dest = s.out / 'report.json'
        tmp = s.out / 'report.json.tmp'
        tmp.write_text(json.dumps(s.rep, indent=2, default=str))
        tmp.replace(dest)

    def write_route(s):
        """route.json: this passed run's exact controller timeline per emulator session, with the state after every
        scenario step, bound to the ROM, ELF, scenario and start save. `--replay` plays it back."""
        route = dict(version=1, rom_sha256=s.rep.get('rom_sha256'), elf_sha256=s.rep.get('elf_sha256'),
                     scenario_sha256=s.rep.get('scenario_sha256'), start=s.rep.get('start'),
                     evidence=s.rep.get('evidence', {}).get('start'),
                     sessions=[dict(save_sha256=x['save_sha256'], frames=x['session'].frames, timeline=x['session'].timeline)
                               for x in s.sessions], boundaries=getattr(s, 'boundaries', []))
        (s.out / 'route.json').write_text(json.dumps(route, separators=(',', ':')))
        s.rep['route'] = dict(file='route.json', sha256=hashlib.sha256((s.out / 'route.json').read_bytes()).hexdigest(),
                              inputs=sum(len(x['timeline']) for x in route['sessions']))

    REPLAY_KEYS = ('scene', 'entrance', 'x', 'y', 'z', 'facing', 'coins', 'flags')

    def go_replay(s, route):
        """Play a recorded route instead of the scenario's live steps: the same inputs at the same frames, checking
        the state after every scenario step against the recording and every `expect` step's own assertions. The
        first difference stops the run as a route divergence (the game, the ROM or the start changed); nothing is
        patched to make it match."""
        s.s = None
        s.rep['status'] = 'running'; s.rep['replay'] = dict(route_sha256=hashlib.sha256(json.dumps(route, sort_keys=True).encode()).hexdigest())
        try:
            validate_replay_route(route, s.sc, s.rep)
            if (s.out / 'session0').exists():
                raise Fail('replay requires a fresh output directory')
            missing = [n for n in s.sc.get('requires_symbols', []) if n not in s.sym]
            if missing: raise Fail(f'ROM/ELF lacks required symbols {missing}')
            s.rep['replay']['elf_changed'] = route.get('elf_sha256') != s.rep.get('elf_sha256')
            if route.get('rom_sha256') != s.rep.get('rom_sha256'):
                s.rep['replay']['rom_changed'] = True        # allowed, and said: the checks decide whether it still holds
            s.make_save()
            for k, sess in enumerate(route['sessions']):
                save = s.save if k == 0 else s.next_save
                s.start_session(save)
                if s.sessions[-1]['save_sha256'] != sess['save_sha256']:
                    raise Fail(f'route session {k}: start save differs from the recording')
                pos = 0
                for b in [b for b in route['boundaries'] if b['session'] == k]:
                    pos = s.s.replay_until(sess['timeline'], b['frame'], pos)
                    st = s.sc['steps'][b['index']]
                    now = s.snap([int(f, 0) for f in b['state'].get('flags', {})])
                    diff = {key: (b['state'].get(key), now.get(key)) for key in s.REPLAY_KEYS if b['state'].get(key) != now.get(key)}
                    if diff:
                        raise Fail(f'route diverged after step {b["index"]}: {diff}')
                    if 'remember_items' in st:
                        s.item_base = {hex(int(str(n),0)): s.item_count(int(str(n),0)) for n in st['remember_items']}
                    if 'remember_coins' in st: s.coin_base = now['coins']
                    for condition in ('expect', 'until', 'reload', 'conditions'):
                        if isinstance(st.get(condition), dict):
                            bad = s.check(st[condition])
                            if bad: raise Fail(f'step {b["index"]} {condition} failed on replay: {bad}')
                    if 'shot' in st:
                        file = s.shot(f'replay-visual-{b["index"]}')
                        actual = visual_fingerprint(s.out / file)
                        expected = b.get('visual_sha256')
                        s.rep.setdefault('visual_checkpoints', []).append(dict(index=b['index'], file=file, expected=expected, actual=actual, status='unverified' if expected is None else 'identical' if expected==actual else 'changed'))
                    s.rep['steps'].append(dict(index=b['index'], session=k, frame=b['frame'], state=now))
                    s.rep['last_completed'] = dict(index=b['index'], state=now); s.write_report()
                pos = s.s.replay_until(sess['timeline'], sess['frames'], pos)
                if pos != len(sess['timeline']) or s.s.frames != sess['frames']:
                    raise Fail(f'route session {k}: incomplete input or frame coverage')
                s.s.sync_save(); s.next_save = s.out / f'replay-session-{k}.sav'
                s.next_save.write_bytes((s.s.work / 'qa.sav').read_bytes()); s.s.stop()
            s.rep['replay']['coverage'] = dict(required=len(s.sc['steps']), verified=len(s.rep['steps']), sessions=len(route['sessions']))
            visual = s.rep.get('visual_checkpoints', [])
            s.rep['visual_status'] = 'review-required' if any(v['status']!='identical' for v in visual) else 'pixel-identical' if visual else 'unverified'
            s.rep['ok'] = True; s.rep['status'] = 'passed'
            s.rep['evidence']['inputs'] = 'recorded controller route replayed frame-exact through the core key register (headless libmgba 0.10.5)'
        except Fail as e: s.rep['error'] = str(e); s.rep['status'] = 'failed'; s.rep['failure_kind'] = 'route'
        except Exception as e: s.rep['error'] = f'{type(e).__name__}: {e}'; s.rep['status'] = 'failed'; s.rep['failure_kind'] = 'harness'
        finally:
            s.write_report()
            if s.s and getattr(s.s, 'p', None): s.s.stop()
        return s.rep['ok']

    def go(s):
        miss = [n for n in s.sc.get('requires_symbols', []) if n not in s.sym]
        if miss: s.rep['error'] = f'ROM/ELF lacks required symbols {miss}: wrong build for this scenario'; (s.out / 'report.json').write_text(json.dumps(s.rep, indent=2)); return False
        s.s = None
        s.rep['status'] = 'running'
        s.rep['current_step'] = {'phase': 'prepare'}
        s.write_report()
        try:
            s.make_save()
            s.rep['current_step'] = {'phase': 'boot'}; s.write_report()
            s.start_session(s.save); s.boot(); s.shot('start')
            last_state = s.rep.get('boot_state')
            for i, st in enumerate(s.sc['steps']):
                s.rep['current_step'] = dict(index=i, step=st, last_state=last_state)
                s.write_report()
                s.step(i, st)
                conditions = next((st[k] for k in ('expect', 'until', 'reload', 'conditions') if isinstance(st.get(k), dict)), {})
                last_state = s.observe(conditions)
                s.rep['last_completed'] = dict(index=i, state=last_state)
                if s.backend == 'headless':
                    boundary = dict(index=i, session=len(s.sessions) - 1, frame=s.s.frames, state=last_state)
                    if 'shot' in st: boundary['visual_sha256'] = visual_fingerprint(s.out / s.rep['steps'][-1]['file'])
                    s.boundaries = getattr(s, 'boundaries', []) + [boundary]
                s.rep.pop('loop_progress', None)
                s.write_report()
            s.rep['ok'] = True
            s.rep['status'] = 'passed'
            s.rep['current_step'] = None
            if s.backend == 'headless':
                s.write_route()
        except Fail as e: s.rep['error'] = str(e); s.rep['status'] = 'failed'
        except Exception as e: s.rep['error'] = f'{type(e).__name__}: {e}'; s.rep['status'] = 'failed'
        finally:
            # Persist the result before cleanup, which can itself stall.
            s.write_report()
            if s.s: s.s.stop()
        return s.rep['ok']

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('scenario'); ap.add_argument('--rom'); ap.add_argument('--elf'); ap.add_argument('--appimage'); ap.add_argument('--out'); ap.add_argument('--base-save')
    ap.add_argument('--backend', choices=('qt', 'headless'), default=os.environ.get('ASHFALL_BACKEND', 'qt'), help='headless: libmgba via headless/mgba_host, game-time and parallel-safe')
    ap.add_argument('--replay', help='headless only: play this recorded route.json instead of the live steps')
    a = ap.parse_args(); here = Path(__file__).resolve().parent; sc = json.loads(Path(a.scenario).read_text())
    env = lambda k, d: os.environ.get(k, d)
    rom = a.rom or env('ASHFALL_ROM', '/home/claude/native245/out/tbs-en/tbs-en.gba'); elf = a.elf or env('ASHFALL_ELF', str(Path(rom).with_name('tbs-en.elf')))
    app = a.appimage or env('ASHFALL_MGBA', '/home/claude/s/mgba/squashfs-root'); base = a.base_save or env('ASHFALL_BASE_SAVE', str(here / 'original.sav'))
    out = a.out or str(here / 'runs' / sc.get('name', 'run'))
    r = Run(sc, rom, elf, app, out, base, 'headless' if a.replay else a.backend)
    r.rep['scenario_file'] = str(Path(a.scenario).resolve())         # lets evidence_register read its assignments
    ok = r.go_replay(json.loads(Path(a.replay).read_text())) if a.replay else r.go()
    rep = json.loads((Path(out) / 'report.json').read_text())
    print(json.dumps({k: rep.get(k) for k in ('scenario', 'ok', 'error')}), '| start:', rep['evidence']['start']); sys.exit(0 if ok else 1)
if __name__ == '__main__': main()
