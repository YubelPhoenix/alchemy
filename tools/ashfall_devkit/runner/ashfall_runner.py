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
Conditions: scene:"SceneId_X"|int, coins:int|{"min":a,"max":b}, hp:"max"|int, pp:"max"|int, flags:{"0xa6a":1}, x/z:{"min":..,"max":..}, near:[x,z,tol]
Exit 0 only if every assertion holds. Report: DIR/report.json + screenshots."""
import argparse, json, os, struct, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import qt_driver as q
import save_patch as sp
import vram_check as vc

HP_OFF = 0x2c0 + 0x34      # gSaveBlock: leader unit stats hpMax,ppMax,hp,pp (s16 x4) -- same layout the diagnostic refuge script used
class Fail(Exception): pass

def nm(elf):
    t = {}
    for l in subprocess.check_output(['nm', str(elf)], text=True).splitlines():
        p = l.split()
        if len(p) == 3: t[p[2]] = int(p[0], 16)
    return t

class Run:
    def __init__(s, sc, rom, elf, app, out, base):
        s.sc, s.rom, s.elf, s.app, s.out, s.base = sc, Path(rom), Path(elf), Path(app), Path(out), Path(base); s.out.mkdir(parents=True, exist_ok=True)
        s.sym = nm(elf); s.rep = dict(scenario=sc.get('name'), rom_sha256=__import__('hashlib').sha256(s.rom.read_bytes()).hexdigest(), start=None, steps=[], ok=False, evidence=dict(
            start='', inputs='ordinary controller key presses (X11 XTest) into mGBA', reads='read-only memory reads via the GDB stub (diagnostic-emulator)', hardware='NOT hardware'))
    def scene_id(s, v): return v if isinstance(v, int) else s.sym[v]
    # ---- start -------------------------------------------------------------------------------------------------
    def make_save(s):
        st = s.sc['start']
        if st.get('mode', 'diagnostic') == 'natural': s.save = None; s.rep['start'] = dict(mode='natural'); s.rep['evidence']['start'] = 'natural new game (title screen)'; return
        if st.get('mode') == 'real_save':      # DIAGNOSTIC: a copy of a real player save (never modified in place), restamped for this ROM so it is not redirected to the last sanctum
            src = Path(os.environ.get('ASHFALL_REAL_SAVE') or st['file']); sav = sp.Sav(src.read_bytes()); b = sav.buffer(st.get('source_slot', 2))
            stamp = sp.rom_build_stamp(s.rom.read_bytes(), s.sym['Resource_BuildStamp']); old = sp.stamp_diagnostic_buffer(b, stamp); sav.store(0, b)
            s.save = s.out / 'diagnostic.sav'; s.save.write_bytes(sav.d); s.rep['start'] = dict(mode='real_save', source=str(src), source_slot=st.get('source_slot', 2), restamp=[hex(old & 0xffff), hex(stamp)])
            s.rep['evidence']['start'] = 'DIAGNOSTIC restamped copy of a real save (file copied to slot 0, build stamp + checksums updated) - NOT natural progression, original untouched'; return
        if st.get('mode') == 'real_save':      # DISPOSABLE restamped copy of a real player save (slot `slot`, 0-based) placed in file 0; never modifies the original
            sav = sp.Sav(Path(st['file']).read_bytes()); b = sav.buffer(st.get('slot', 2)); stamp = sp.rom_build_stamp(s.rom.read_bytes(), s.sym['Resource_BuildStamp']); sp.stamp_diagnostic_buffer(b, stamp)
            sav.store(0, b); s.save = s.out / 'diagnostic.sav'; s.save.write_bytes(sav.d)
            s.rep['start'] = dict(mode='real_save', source=st['file'], slot=st.get('slot', 2), stamp=hex(stamp)); s.rep['evidence']['start'] = 'DIAGNOSTIC restamped disposable copy of a real save (party/flags/position preserved) - NOT natural progression, NOT the unmodified save'; return
        sav = sp.Sav(s.base.read_bytes()); b = sav.buffer(0)
        for k, v in [('sceneId', s.scene_id(st['scene'])), ('entrance', st.get('entrance', 1)), ('x', st['xz'][0] << 16), ('y', 0), ('z', st['xz'][1] << 16), ('layer', st.get('layer', 0))]: sp.sb_put(b, k, v)
        for n in st.get('flags', []): sp.flag_put(b, int(str(n), 0), 1)
        for n in st.get('clear', []): sp.flag_put(b, int(str(n), 0), 0)
        snap = sp.bidx(s.sym['gActorSnapshot'] - 0x02000000); b[snap:snap + 32] = b'\xff' * 32            # party spawns at the saved x/z, not at a stale snapshot
        sb = sp.SAVEBLOCK_OFF
        if 'coins' in st: b[sb + 16:sb + 20] = int(st['coins']).to_bytes(4, 'little')
        if st.get('clear_inventory'):             # diagnostic: empty the leader's inventory
            for k in range(15): struct.pack_into('<H', b, sb + 0x2c0 + 0xd8 + 2 * k, 0)
        if st.get('fill_inventory'):              # diagnostic: fill the leader's 15 inventory slots (struct Unit.inventory at +0xd8) so the bag is full
            for k in range(15): struct.pack_into('<H', b, sb + 0x2c0 + 0xd8 + 2 * k, 0xb4)
        if 'injure' in st:
            i = st['injure']; u = sb + 0x2c0; struct.pack_into('<hh', b, u + 0x14, i.get('gauge_hp', 0x1800), i.get('gauge_pp', 0x1000)); struct.pack_into('<hh', b, u + 0x38, i['hp'], i['pp'])
        sav.store(0, b); s.save = s.out / 'diagnostic.sav'; s.save.write_bytes(sav.d)
        s.rep['start'] = dict(mode='diagnostic', **{k: v for k, v in st.items() if k != 'mode'}); s.rep['evidence']['start'] = 'DIAGNOSTIC patched save (scene/position/flags/coins/injury) - NOT natural progression'
    # ---- state -------------------------------------------------------------------------------------------------
    def state(s):
        g = s.g; g.halt()
        try:
            sb = s.sym['gSaveBlock']; fw = int.from_bytes(g.read(s.sym['gFieldWork'], 4), 'little'); p = int.from_bytes(g.read(fw + 20, 4), 'little') if 0x02000000 <= fw < 0x02040000 else 0
            x, y, z = struct.unpack('<iii', g.read(p + 8, 12)) if 0x02000000 <= p < 0x02040000 else (0, 0, 0)
            hpm, ppm, hp, pp = struct.unpack('<4h', g.read(sb + HP_OFF, 8))
            return dict(scene=int.from_bytes(g.read(sb + 448, 2), 'little'), x=x / 65536, z=z / 65536, coins=int.from_bytes(g.read(sb + 16, 4), 'little'), hpMax=hpm, ppMax=ppm, hp=hp, pp=pp, _flag=lambda n: s.flag(n))
        finally: g.resume()
    def flag(s, n):
        s.g.halt()
        try: return (s.g.read(s.sym['gGameFlagBytes'] + ((n & 0xfff) >> 3), 1)[0] >> (n & 7)) & 1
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
    def snap(s): st = s.state(); return {k: v for k, v in st.items() if not k.startswith('_')}
    def check(s, c, st=None):
        st = st or s.state(); bad = []
        for k, v in c.items():
            if k == 'scene':
                if st['scene'] != s.scene_id(v): bad.append(f'scene {st["scene"]} != {v}({s.scene_id(v)})')
            elif k in ('coins', 'x', 'z'):
                a = st[k]
                lo, hi = (v['min'], v['max']) if isinstance(v, dict) else (v, v)
                if not (lo <= a <= hi if hi is not None else a >= lo): bad.append(f'{k}={a} not in [{lo},{hi}]')
            elif k in ('hp', 'pp'):
                want = st[k + 'Max'] if v == 'max' else v
                if st[k] != want: bad.append(f'{k}={st[k]} != {want}')
            elif k == 'flags':
                for n, want in v.items():
                    if s.flag(int(str(n), 0)) != int(want): bad.append(f'flag {n} != {want}')
            elif k == 'dialogue':
                if (s.dialogue_open()) != (v == 'open'): bad.append(f'dialogue is {"open" if s.dialogue_open() else "closed"}, wanted {v} raw={getattr(s, "dlg_raw", None)}')
            elif k == 'near':
                if abs(st['x'] - v[0]) > v[2] or abs(st['z'] - v[1]) > v[2]: bad.append(f'pos ({st["x"]:.0f},{st["z"]:.0f}) not within {v[2]} of ({v[0]},{v[1]})')
            else: raise Fail(f'unknown condition {k}')
        return bad
    # ---- steps -------------------------------------------------------------------------------------------------
    def shot(s, name): p = s.out / f'{name}.png'; s.s.frame(str(p)); return p.name
    def walk(s, tx, tz, tol=10, budget=60):
        stuck = 0; prev = None; s.trace = []; s.start_scene = s.snap()['scene']
        for _ in range(budget):
            st = s.snap(); x, z = st['x'], st['z']; dx, dz = tx - x, tz - z; s.trace.append((st['scene'], round(x), round(z)))
            if st['scene'] != s.start_scene: return st            # a scene change (door/exit) ends the walk
            if abs(dx) <= tol and abs(dz) <= tol: return st
            stuck = stuck + 1 if prev == (x, z) else 0; prev = (x, z)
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
    def step(s, i, st):
        rec = dict(i=i, step={k: v for k, v in st.items()})
        kind = next((k for k in ('until', 'walk_to', 'expect', 'free', 'native_save', 'reload', 'press', 'shot', 'note', 'wait', 'vram') if k in st), None)
        if kind == 'press':
            for _ in range(st.get('times', 1)): s.s.press(st['press'], st.get('wait', 0.5), hold=st.get('hold', 0.12))
        elif kind == 'vram':   # read-only OBJ VRAM cache/OAM validation (see vram_check.py): allocation failures, ownership, tile references, peak use
            v = st['vram']; samples = []
            for n in range(v.get('samples', 10)):
                samples.append(vc.read_sample(s.g, s.sym)); time.sleep(v.get('interval', 0.4))
                if v.get('shots') and n % v['shots'] == 0: s.shot(f"vram-{i}-{n}")
            rec['vram'] = vc.summarize(samples); rec['vram']['label'] = v.get('label'); rec['vram']['last_entries'] = samples[-1]['entries']
            s.rep.setdefault('vram', []).append(rec['vram'])
            if v.get('fail_on_error', True) and rec['vram']['errors']: s.rep['steps'].append(rec); raise Fail(f"VRAM validation: {rec['vram']['errors']} error(s): {rec['vram']['first_errors'][:3]}")
        elif kind == 'wait': time.sleep(st['wait'])
        elif kind == 'shot': rec['file'] = s.shot(st['shot'])
        elif kind == 'note': pass
        elif kind == 'walk_to':
            r = s.walk(*st['walk_to'], tol=st.get('tol', 10), budget=st.get('budget', 60)); rec['end'] = r; rec['trace'] = s.trace[::max(1, len(s.trace) // 40)]
            if 'expect_scene' in st and r['scene'] != s.scene_id(st['expect_scene']): s.rep['steps'].append(rec); s.rep['trace'] = s.trace
            if 'expect_scene' in st and r['scene'] != s.scene_id(st['expect_scene']): raise Fail(f'walk_to ended in scene {r["scene"]}, wanted {st["expect_scene"]}')
        elif kind == 'until':
            for n in range(st.get('max', 12)):
                if not s.check(st['until']): break
                if st.get('shots'): s.shot(f'until-{i}-{n}')
                s.s.press(st.get('press', 'A'), st.get('wait', 0.7), hold=st.get('hold', 0.12)); rec['presses'] = n + 1
            else:
                if s.check(st['until']): rec['file'] = s.shot(f'FAIL-{i}'); rec['state'] = s.snap(); s.rep['steps'].append(rec); raise Fail(f'until {st["until"]} not reached in {st.get("max", 12)} presses: {s.check(st["until"])}')
        elif kind == 'expect':
            bad = s.check(st['expect']); rec['state'] = s.snap(); rec['ok'] = not bad
            if bad: rec['file'] = s.shot(f'FAIL-{i}'); rec['bad'] = bad; s.rep['steps'].append(rec); raise Fail(f'{st.get("label", "expect")}: {"; ".join(bad)}')
        elif kind == 'free':        # advance dialogue with A ONLY while the message window is open (never blind-press after control returns)
            for n in range(st.get('max', 20)):
                if not s.dialogue_open(): time.sleep(0.4)
                if not s.dialogue_open(): break
                s.s.press('A', st.get('wait', 0.7)); rec['presses'] = n + 1
            else: raise Fail('dialogue still open after max presses')
        elif kind == 'native_save':   # the game's own route: START -> Pause menu -> Save your quest -> file 1 -> Yes -> "saved"
            for k, w in (('START', 1.5), ('A', 1.5), ('A', 2.0), ('LEFT', 0.6)): s.s.press(k, w)
            rec['file_prompt'] = s.shot(f'save-prompt-{i}'); s.s.press('A', 3.0); rec['file_saved'] = s.shot(f'save-done-{i}'); s.s.press('A', 2.5)
            if s.dialogue_open(): raise Fail('save message still open')
            time.sleep(1.0); sav = sp.Sav((s.s.work / 'qa.sav').read_bytes()); b = sav.buffer(0)
            rec['saved_file'] = dict(scene=sp.sb_get(b, 'sceneId'), flags={n: sp.flag_get(b, int(str(n), 0)) for n in st['native_save'].get('flags', [])}, coins=int.from_bytes(b[sp.SAVEBLOCK_OFF + 16:sp.SAVEBLOCK_OFF + 20], 'little'))
            s.saved = s.out / f'native-save-{i}.sav'; s.saved.write_bytes((s.s.work / 'qa.sav').read_bytes()); s.rep['evidence']['save'] = 'NATIVE save through the game\'s own Pause menu; the cartridge file was read back'
        elif kind == 'reload':        # power-cycle with the natively written save and Continue with ordinary keys
            if not getattr(s, 'saved', None): raise Fail('reload needs a native_save step first')
            s.s.stop(); s.start_session(s.saved); s.continue_game(); rec['state'] = s.snap()
            if st['reload'] != True and s.check(st['reload']): raise Fail(f'after reload: {s.check(st["reload"])}')
        else: raise Fail(f'unknown step {sorted(st)}')
        s.rep['steps'].append(rec)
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
        if st.get('mode', 'diagnostic') == 'natural': raise Fail('natural-start scenarios are not implemented in the runner yet (use natural_boot.py)')
        want = s.scene_id(st['scene']); s.rep['boot_inputs'] = []
        for k in ('START', 'START') + ('A',) * 30:
            s.s.press(k, 0.4); r = s.snap(); s.rep['boot_inputs'].append(k)
            if r['scene'] == want and r['x'] > 0: break
        if not (r['scene'] == want and r['x'] > 0): raise Fail(f'boot did not reach {st["scene"]}: {r}')
        time.sleep(0.8); s.rep['boot_state'] = r
    def start_session(s, save):
        s.s = q.Session(s.app, s.rom, s.out / f'session{getattr(s, "n", 0)}', gdb=True, save=save, isolate=os.environ.get("ASHFALL_SINGLE_SESSION") != "1", gdb_port=2345 if os.environ.get("ASHFALL_SINGLE_SESSION") == "1" else None); s.n = getattr(s, 'n', 0) + 1; s.s.start()
        time.sleep(2); s.g = s.s.gdb(); s.g.resume(); time.sleep(1.3); s.rep['focus'] = s.focus()
    def continue_game(s):
        for k in ('START', 'START') + ('A',) * 30:
            s.s.press(k, 0.4); r = s.snap(); s.rep.setdefault('boot_inputs', []).append(k)
            if r['scene'] not in (0, 1) and r['x'] > 0: break
        else: raise Fail('Continue did not reach a field scene')
        time.sleep(0.8)
    def go(s):
        miss = [n for n in s.sc.get('requires_symbols', []) if n not in s.sym]
        if miss: s.rep['error'] = f'ROM/ELF lacks required symbols {miss}: wrong build for this scenario'; (s.out / 'report.json').write_text(json.dumps(s.rep, indent=2)); return False
        s.make_save(); s.s = None
        try:
            s.start_session(s.save); s.boot(); s.shot('start')
            for i, st in enumerate(s.sc['steps']): s.step(i, st)
            s.rep['ok'] = True
        except Fail as e: s.rep['error'] = str(e)
        except Exception as e: s.rep['error'] = f'{type(e).__name__}: {e}'
        finally:
            if s.s: s.s.stop()
            (s.out / 'report.json').write_text(json.dumps(s.rep, indent=2, default=str))
        return s.rep['ok']

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('scenario'); ap.add_argument('--rom'); ap.add_argument('--elf'); ap.add_argument('--appimage'); ap.add_argument('--out'); ap.add_argument('--base-save')
    a = ap.parse_args(); here = Path(__file__).resolve().parent; sc = json.loads(Path(a.scenario).read_text())
    env = lambda k, d: os.environ.get(k, d)
    rom = a.rom or env('ASHFALL_ROM', '/home/claude/native245/out/tbs-en/tbs-en.gba'); elf = a.elf or env('ASHFALL_ELF', str(Path(rom).with_name('tbs-en.elf')))
    app = a.appimage or env('ASHFALL_MGBA', '/home/claude/s/mgba/squashfs-root'); base = a.base_save or env('ASHFALL_BASE_SAVE', str(here / 'original.sav'))
    out = a.out or str(here / 'runs' / sc.get('name', 'run'))
    ok = Run(sc, rom, elf, app, out, base).go(); rep = json.loads((Path(out) / 'report.json').read_text())
    print(json.dumps({k: rep.get(k) for k in ('scenario', 'ok', 'error')}), '| start:', rep['evidence']['start']); sys.exit(0 if ok else 1)
if __name__ == '__main__': main()
