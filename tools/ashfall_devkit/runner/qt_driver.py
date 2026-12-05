#!/usr/bin/env python3
"""Drive the recovered mGBA 0.10.5 Qt AppImage headlessly (Xvfb) with no Python-Xlib dependency.

Capabilities (all verified by test_qt_driver.py against a fake X app where possible, and by a live run when the AppImage is present):
  * start Xvfb + mgba-qt (unpacked AppImage, no FUSE), software GL, dummy audio, muted
  * key input through the XTEST extension via ctypes (libX11 + libXtst), i.e. ordinary keyboard input
  * screenshots of the whole X screen (PIL.ImageGrab xdisplay) and crops
  * memory/register read over mGBA's built-in GDB stub (-g, port 2345) with a minimal RSP client:
    halts the CPU, reads, resumes.  Reads only; writing is exposed but off by default (natural-play QA must not inject state).
Not provided (and not claimed): Lua scripting (mgba-qt 0.10.5 does not advertise --script), audio capture.
Default key map is mGBA's: A=x B=z L=a R=s Start=Return Select=BackSpace D-pad=arrows."""
from __future__ import annotations
import ctypes, ctypes.util, os, socket, subprocess, sys, time
from pathlib import Path

KEYS = dict(A='x', B='z', L='a', R='s', START='Return', SELECT='BackSpace', UP='Up', DOWN='Down', LEFT='Left', RIGHT='Right')


class X:
    def __init__(self, display):
        self.x11 = ctypes.CDLL(ctypes.util.find_library('X11') or 'libX11.so.6')
        self.tst = ctypes.CDLL(ctypes.util.find_library('Xtst') or 'libXtst.so.6')
        self.x11.XOpenDisplay.restype = ctypes.c_void_p; self.x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
        self.x11.XStringToKeysym.restype = ctypes.c_ulong; self.x11.XStringToKeysym.argtypes = [ctypes.c_char_p]
        self.x11.XKeysymToKeycode.restype = ctypes.c_ubyte; self.x11.XKeysymToKeycode.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
        self.x11.XFlush.argtypes = [ctypes.c_void_p]; self.x11.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.tst.XTestFakeKeyEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_int, ctypes.c_ulong]
        self.dpy = self.x11.XOpenDisplay(display.encode())
        if not self.dpy: raise RuntimeError(f'cannot open display {display}')

    def key(self, name, hold=0.12):
        kc = self.x11.XKeysymToKeycode(self.dpy, self.x11.XStringToKeysym(name.encode()))
        if not kc: raise ValueError(f'no keycode for {name}')
        self.tst.XTestFakeKeyEvent(self.dpy, kc, 1, 0); self.x11.XSync(self.dpy, 0); time.sleep(hold)
        self.tst.XTestFakeKeyEvent(self.dpy, kc, 0, 0); self.x11.XSync(self.dpy, 0)

    def simultaneous(self, names, hold=0.15):
        """Ordinary XTest key events, pressed together (e.g. two D-pad axes)."""
        codes = [self.x11.XKeysymToKeycode(self.dpy, self.x11.XStringToKeysym(n.encode())) for n in names]
        if not codes or any(not c for c in codes) or len(set(codes)) != len(codes): raise ValueError(f'invalid key combination {names}')
        for c in codes: self.tst.XTestFakeKeyEvent(self.dpy, c, 1, 0)
        self.x11.XSync(self.dpy, 0)
        try: time.sleep(hold)
        finally:
            for c in reversed(codes): self.tst.XTestFakeKeyEvent(self.dpy, c, 0, 0)
            self.x11.XSync(self.dpy, 0)

    def chord(self, mod, name, hold=0.15):
        mk = self.x11.XKeysymToKeycode(self.dpy, self.x11.XStringToKeysym(mod.encode()))
        self.tst.XTestFakeKeyEvent(self.dpy, mk, 1, 0); self.x11.XSync(self.dpy, 0); time.sleep(0.05)
        self.key(name, hold)
        self.tst.XTestFakeKeyEvent(self.dpy, mk, 0, 0); self.x11.XSync(self.dpy, 0)


_LO_UP = ("import fcntl,socket,struct,sys,os;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);"
          "f=struct.pack('16sH14x',b'lo',0x1|0x40);fcntl.ioctl(s,0x8914,f);os.execvp(sys.argv[1],sys.argv[1:])")   # SIOCSIFFLAGS lo UP|RUNNING, then exec

def _connect(port, timeout, netns_pid=None):
    """Connect to the GDB stub; when the emulator lives in its own network namespace, join it from a helper thread
    (the socket stays in that namespace, so it can be used from any thread afterwards)."""
    if not netns_pid: return socket.create_connection(('127.0.0.1', port), timeout=timeout)
    import threading; box = {}
    def run():
        try:
            fd = os.open(f'/proc/{netns_pid}/ns/net', os.O_RDONLY); os.setns(fd, os.CLONE_NEWNET); os.close(fd)
            box['s'] = socket.create_connection(('127.0.0.1', port), timeout=timeout)
        except Exception as e: box['e'] = e
    t = threading.Thread(target=run); t.start(); t.join()
    if 'e' in box: raise OSError(str(box['e']))
    return box['s']

class Gdb:
    """Minimal GDB remote-serial-protocol client (read-oriented)."""
    def __init__(self, port=2345, timeout=5.0, netns_pid=None):
        for _ in range(60):                                   # the stub appears a few seconds after mgba-qt starts
            try: self.s = _connect(port, timeout, netns_pid); break
            except OSError: time.sleep(0.5)
        else: raise ConnectionError(f'no GDB stub on port {port}')
        # RSP sends tiny ACK and command packets; disable Nagle to avoid
        # delayed-ACK latency during many short read-only assertions.
        self.s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.s.settimeout(timeout)
        self._rx = b''
        self._running = False
        self._cmd('?')

    @staticmethod
    def _sum(b): return sum(b) & 0xff

    def _packet(self):
        """Consume exactly one checksummed RSP frame; keep coalesced frames.

        ACK bytes and debugger stop notifications are not memory replies.
        Never silently accept a short or malformed memory read.
        """
        while True:
            start = self._rx.find(b'$')
            if start >= 0:
                end = self._rx.find(b'#', start + 1)
                if end >= 0 and len(self._rx) >= end + 3:
                    body = self._rx[start + 1:end]
                    checksum = self._rx[end + 1:end + 3]
                    self._rx = self._rx[end + 3:]
                    if checksum.lower() != f'{self._sum(body):02x}'.encode():
                        self.s.sendall(b'-')
                        continue
                    self.s.sendall(b'+')
                    return body.decode('ascii')
            else:
                self._rx = b''  # standalone +/- ACKs
            ch = self.s.recv(4096)
            if not ch: raise ConnectionError('gdb stub closed')
            self._rx += ch

    @staticmethod
    def _stop_reply(body):
        return len(body) >= 3 and body[0] in 'STWX' and all(c in '0123456789abcdefABCDEF' for c in body[1:3])

    def _cmd(self, c: str) -> str:
        b = c.encode(); self.s.sendall(b'$' + b + b'#' + f'{self._sum(b):02x}'.encode())
        for _ in range(8):
            body = self._packet()
            if c != '?' and self._stop_reply(body):
                continue  # delayed interrupt response, not the command reply
            return body
        raise IOError(f'gdb {c}: too many unsolicited stop replies')

    def read(self, addr: int, n: int) -> bytes:
        out = b''
        while n > 0:
            k = min(n, 0x200); r = self._cmd(f'm{addr:x},{k:x}')
            if r.startswith('E'): raise IOError(f'gdb read {addr:#x}+{k} failed: {r}')
            if len(r) != 2 * k or any(c not in '0123456789abcdefABCDEF' for c in r):
                raise IOError(f'gdb read {addr:#x}+{k}: invalid response {r[:80]!r}')
            out += bytes.fromhex(r); addr += k; n -= k
        return out

    def regs(self) -> dict:
        r = bytes.fromhex(self._cmd('g')); return {f'r{i}': int.from_bytes(r[i * 4:i * 4 + 4], 'little') for i in range(len(r) // 4)}

    def resume(self):
        if not self._running:
            self.s.sendall(b'$c#63')
            self._running = True

    def halt(self):
        if not self._running: return
        self.s.sendall(b'\x03')
        for _ in range(8):
            body = self._packet()
            if self._stop_reply(body):
                self._running = False
                return
        raise IOError('gdb interrupt did not return a stop notification')

    def write(self, addr, data: bytes, allow=False):
        if not allow: raise PermissionError('memory writes are disabled (natural-play QA must not inject state)')
        r = self._cmd(f'M{addr:x},{len(data):x}:{data.hex()}')
        if r != 'OK': raise IOError(r)


def proc_identity(pid):
    """pid + kernel start time + executable name: lets a later run kill an orphan only if it is STILL the same process (pids get reused)."""
    try:
        stat = Path(f'/proc/{pid}/stat').read_text(); start = stat.rsplit(')', 1)[1].split()[19]
        return dict(pid=pid, start=start, exe=Path(os.readlink(f'/proc/{pid}/exe')).name)
    except OSError: return dict(pid=pid, start=None, exe=None)

def same_process(ident):
    cur = proc_identity(ident['pid']); return bool(ident.get('start')) and cur['start'] == ident['start'] and cur['exe'] == ident['exe']

def free_port():
    """Ask the OS for an unused TCP port so concurrent QA sessions never share a debugger port."""
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

def free_display(start=100, end=400):
    """First X display number with no lock file/socket (concurrent Xvfb sessions)."""
    for n in range(start, end):
        if not Path(f'/tmp/.X{n}-lock').exists() and not Path(f'/tmp/.X11-unix/X{n}').exists(): return f':{n}'
    raise RuntimeError('no free X display')


class Session:
    def __init__(self, appdir: Path, rom: Path, work: Path, display=None, gdb=False, scale=3, save=None, gdb_port=None, isolate=True):
        self._auto_display = display is None; self.isolate = isolate and gdb; self.gdb_port = gdb_port or free_port()
        self.save = Path(save).resolve() if save else None
        self.appdir, self.rom, self.work, self.display, self.gdb_on, self.scale = Path(appdir).resolve(), Path(rom).resolve(), Path(work).resolve(), display, gdb, scale
        self.procs = []

    def gdb(self, timeout=15.0):
        return Gdb(port=2345 if self.isolate else self.gdb_port, timeout=timeout, netns_pid=self.procs[-1].pid if self.isolate else None)

    def start(self):
        if self._auto_display: self.display = free_display()
        self.work.mkdir(parents=True, exist_ok=True)
        (self.work / 'home').mkdir(exist_ok=True); xa = self.work / 'xauthority'; xa.touch()
        if self.gdb_on:   # mgba-qt reads its GDB port from the per-session qt.ini ([gdb] port), so concurrent sessions never share 2345
            cfg = self.work / 'home' / '.config' / 'mgba'; cfg.mkdir(parents=True, exist_ok=True)
            (cfg / 'qt.ini').write_text(f'[gdb]\nport={self.gdb_port}\nbindAddress=127.0.0.1\n')
        rom = self.work / 'qa.gba'; rom.write_bytes(self.rom.read_bytes())
        if self.save: (self.work / 'qa.sav').write_bytes(self.save.read_bytes())          # a COPY: the supplied save is never modified
        env = dict(os.environ, DISPLAY=self.display, XAUTHORITY=str(xa), HOME=str(self.work / 'home'), SDL_AUDIODRIVER='dummy', QT_OPENGL='software',
                   LD_LIBRARY_PATH=str(self.appdir / 'usr/lib'), QT_QPA_PLATFORM='xcb')
        self.procs.append(subprocess.Popen(['Xvfb', self.display, '-screen', '0', '1024x768x24', '-ac'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env))
        time.sleep(0.8)
        cmd = [str(self.appdir / 'usr/bin/mgba-qt'), '-C', 'audioDriver=1', '-C', 'displayDriver=0', '-C', 'mute=1', f'-{self.scale}'] + (['-g'] if self.gdb_on else []) + [str(rom)]
        if self.isolate: cmd = ['unshare', '-n', sys.executable, '-c', _LO_UP] + cmd     # private loopback => every session can use mGBA's fixed GDB port 2345
        self.procs.append(subprocess.Popen(cmd, stdout=open(self.work / 'mgba.log', 'w'), stderr=subprocess.STDOUT, env=env, cwd=self.work))
        import json as _j; (self.work / 'pids.json').write_text(_j.dumps([proc_identity(p.pid) for p in self.procs]))   # lets a later run reap orphans after an interruption
        self.x = None
        for _ in range(40):
            try: self.x = X(self.display); break
            except RuntimeError: time.sleep(0.25)
        return self

    def press(self, name, wait=0.5, hold=0.12):
        self.x.key(KEYS.get(name.upper(), name), hold); time.sleep(wait)

    def press_combo(self, names, wait=0.5, hold=0.12):
        self.x.simultaneous([KEYS.get(n.upper(), n) for n in names], hold); time.sleep(wait)

    def save_state(self, n=1):
        """mGBA default binding Shift+F<n> (diagnostic checkpoint; label evidence accordingly)."""
        self.x.chord('Shift_L', f'F{n}'); time.sleep(0.8)

    def load_state(self, n=1):
        self.x.key(f'F{n}', 0.15); time.sleep(1.0)

    def shot(self, path):
        from PIL import ImageGrab
        im = ImageGrab.grab(xdisplay=self.display); im.save(path); return im

    GAME_RECT = (272, 236, 992, 716)      # 240x160 at -3 scale inside the 1024x768 Xvfb screen (no window manager)

    def frame(self, path=None):
        im = self.shot(path or os.devnull) if False else self._grab()
        g = im.crop(self.GAME_RECT).resize((240, 160)) if self.scale == 3 else im
        if path: g.save(path)
        return g

    def _grab(self):
        from PIL import ImageGrab
        return ImageGrab.grab(xdisplay=self.display)

    def stop(self):
        for p in reversed(self.procs):
            p.terminate()
            try: p.wait(5)
            except subprocess.TimeoutExpired: p.kill()
        self.procs = []

    def __enter__(self): return self.start()
    def __exit__(self, *a): self.stop()


# ---- symbol-aware monitors (read-only) ---------------------------------------------------------------------------------
def elf_symbols(elf_path):
    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import engine_capacity as ec
    data = Path(elf_path).read_bytes(); return ec.symbols(data, ec.sections(data))


class Monitor:
    """Reads game state through the GDB stub using addresses from the build's own ELF symbols.
    flag(n) follows GAME_FLAG_BYTE: byte = (n << 20) >> 23 (i.e. (n & 0xfff) >> 3), bit = n & 7 (bit order is the engine's
    GameFlag_GetByte layout; verify against a known flag before trusting it - see calibrate())."""
    def __init__(self, gdb: Gdb, symbols: dict):
        self.g, self.sym = gdb, symbols

    def addr(self, name):
        if name not in self.sym: raise KeyError(f'{name} not in ELF symbols')
        return self.sym[name][0]

    def bytes_of(self, name, n=None):
        a, sz, _ = self.sym[name]; return self.g.read(a, n or sz or 1)

    def flag(self, n: int) -> int:
        b = self.g.read(self.addr('gGameFlagBytes') + (((n & 0xfff) << 20) & 0xffffffff) // (1 << 23), 1)[0]
        return (b >> (n & 7)) & 1

    def set_flags(self, ns):
        return {hex(n): self.flag(n) for n in ns}


# gSaveBlock field offsets derived from games/tbs/include/save_block.h by natural alignment (u32/s32 4, s16/u16 2).  CALIBRATE
# against a state whose scene is known before trusting them on another build.
SAVE_FIELDS = dict(buildStamp=(0, 4), playTime=(4, 4), sceneId=(448, 2), entrance=(450, 2), restartScene=(452, 2), restartEntrance=(454, 2),
                   returnScene=(456, 2), returnEntrance=(458, 2), area=(460, 2), afterBattleScene=(462, 2), afterBattleEntrance=(464, 2),
                   defeatScene=(466, 2), defeatEntrance=(468, 2), special=(470, 2), mapId=(474, 2), x=(476, 4), y=(480, 4), z=(484, 4),
                   heading=(488, 4), layer=(492, 2), battleMusic=(494, 2), sceneMusic=(496, 2), leaderActorId=(0x1f4, 4))


def _monitor_save(self, name: str, signed=True) -> int:
    off, n = SAVE_FIELDS[name]
    return int.from_bytes(self.g.read(self.addr('gSaveBlock') + off, n), 'little', signed=signed)


def _monitor_scene_name(self, scene_id: int):
    """Scene ids in the ELF are absolute symbols SceneId_<Name> (value = id)."""
    for k, v in self.sym.items():
        if k.startswith('SceneId_') and v[0] == scene_id: return k[8:]
    return None


def _monitor_bgm(self) -> int:
    return int.from_bytes(self.g.read(self.addr('gCurrentBgm'), 2), 'little')


Monitor.save = _monitor_save
Monitor.scene_name = _monitor_scene_name
Monitor.bgm = _monitor_bgm


def _monitor_song_headers(self, n=64):
    """gSongTable rows are 8 bytes: header pointer, player, player.  Returns [header pointer per song id]."""
    raw = self.g.read(self.addr('gSongTable'), 8 * n)
    return [int.from_bytes(raw[i * 8:i * 8 + 4], 'little') for i in range(n)]


def _monitor_playing(self, player='gMPlayInfo_BGM', n=64):
    """The song id the BGM music player is playing, from MusicPlayerInfo.songHeader (+0) matched in gSongTable, plus its status word
    (+4; 0 = stopped).  This is the real player state, unlike gCurrentBgm (which also reports jingles).  Returns (song_id|None, status)."""
    a = self.addr(player); hdr = int.from_bytes(self.g.read(a, 4), 'little'); status = int.from_bytes(self.g.read(a + 4, 4), 'little')
    heads = self.song_headers(n)
    ids = [i for i, h in enumerate(heads) if h == hdr and hdr]
    # several rows may share dummy_song_header; prefer the lowest id that is not the dummy
    dummy = self.sym.get('dummy_song_header', (None,))[0]
    ids = [i for i in ids if heads[i] != dummy] or ids
    return (ids[0] if ids else None), status


Monitor.song_headers = _monitor_song_headers
Monitor.playing = _monitor_playing


def continue_from_file_screen(s: 'Session', g: Gdb, m: Monitor, timeout=40) -> int:
    """From a cold boot with a battery save present: wait for the title, then confirm Continue with ordinary key presses until the scene
    leaves the File Screen (scene id 1).  Presses A only while still on the File Screen, so it never opens a field menu.  Returns the scene id."""
    time.sleep(2); g.resume(); time.sleep(12)
    for _ in range(6): s.press('START', 2.5)
    t0 = time.time()
    while time.time() - t0 < timeout:
        g.halt(); sc = m.save('sceneId'); g.resume()
        if sc not in (0, 1): return sc
        s.press('A', 2.5)
    raise TimeoutError('still on the File Screen')


def _gdb_break(self, addr: int, kind=2):
    """Insert a breakpoint (Thumb functions: pass the even address, kind 2).  Returns True when the stub accepts it."""
    return self._cmd(f'Z0,{addr:x},{kind}') == 'OK'


def _gdb_wait_stop(self, timeout=1.0):
    """Wait for a stop reply (T/S packet) after `resume`; None on timeout."""
    self.s.settimeout(timeout)
    try:
        buf = self.s.recv(4096)
    except OSError:
        return None
    finally:
        self.s.settimeout(5.0)
    if b'$' in buf:
        self.s.sendall(b'+')
        return buf[buf.index(b'$') + 1:buf.index(b'#')].decode(errors='replace') if b'#' in buf else buf.decode(errors='replace')
    return None


Gdb.break_at = _gdb_break
Gdb.wait_stop = _gdb_wait_stop


def trace_song_requests(g: 'Gdb', sym: dict, seconds: float, funcs=('m4aSongNumStart', 'm4aSongNumStartOrChange', 'm4aSongNumStartOrContinue')):
    """Log every song id requested from the m4a layer for `seconds` of wall time: (t, function, r0).  r0 is the first argument (song id).
    Uses breakpoints only; the CPU is resumed after each hit.  Returns a list (empty means no request was made)."""
    bp = {}
    for f in funcs:
        if f in sym:
            a = sym[f][0] & ~1
            if g.break_at(a): bp[a] = f
    if not bp: raise RuntimeError('stub refused every breakpoint')
    out = []; t0 = time.time(); g.resume()
    while time.time() - t0 < seconds:
        r = g.wait_stop(0.5)
        if r is None: continue
        regs = g.regs(); pc = regs['r15'] & ~1
        out.append((round(time.time() - t0, 2), bp.get(pc, hex(pc)), regs['r0'] & 0xffff))
        g.resume()
    g.halt()
    for a in bp: g._cmd(f'z0,{a:x},2')
    return out


class SongTracer:
    """Background tracer: breakpoints on Sound_PlaySong (the game's single entry for every song request; r0 = id | flags) and the m4a start
    functions.  Records (seconds, function, song id) while the main thread keeps pressing keys.  While running, the main thread must not use
    the Gdb object; call stop() first.  Song ids are masked with 0x1ff (SONG_NUM_MASK is checked against sound.c by the caller)."""
    def __init__(self, g: Gdb, sym: dict, funcs=('Sound_PlaySong', 'm4aSongNumStart', 'm4aSongNumStartOrChange', 'm4aSongNumStartOrContinue'), mask=0xffff):
        import threading
        self.g, self.sym, self.mask, self.log, self._stop = g, sym, mask, [], False
        self.bp = {}
        for f in funcs:
            if f in sym and g.break_at(sym[f][0] & ~1): self.bp[sym[f][0] & ~1] = f
        if not self.bp: raise RuntimeError('the stub refused every breakpoint')
        self.t0 = time.time(); self.th = threading.Thread(target=self._run, daemon=True)

    def start(self):
        self.g.resume(); self.th.start(); return self

    def _run(self):
        while not self._stop:
            r = self.g.wait_stop(0.3)
            if r is None: continue
            regs = self.g.regs(); pc = regs['r15'] & ~1
            self.log.append((round(time.time() - self.t0, 1), self.bp.get(pc, hex(pc)), regs['r0'] & self.mask))
            self.g.resume()

    def stop(self):
        self._stop = True; self.th.join(3); self.g.halt()
        for a in self.bp: self.g._cmd(f'z0,{a:x},2')
        return self.log


def position(m: Monitor, g: Gdb):
    """(scene_id, x_px, z_px, layer) of the party leader from gSaveBlock (16.16 fixed -> pixels)."""
    g.halt(); r = (m.save('sceneId'), m.save('x') >> 16, m.save('z') >> 16, m.save('layer')); g.resume(); return r


def walk_towards(s: 'Session', g: Gdb, m: Monitor, tx: int, tz: int, tol=10, budget=60, log=None):
    """Greedy feedback walker using ordinary key holds.  Moves along the axis with the larger remaining distance; when a hold produces no
    movement it tries the other axis, then sidesteps.  Reads position between holds.  Natural input only; returns the final position."""
    stuck = 0; prev = None
    for _ in range(budget):
        sc, x, z, _l = position(m, g)
        if log is not None: log.append((x, z))
        dx, dz = tx - x, tz - z
        if abs(dx) <= tol and abs(dz) <= tol: return sc, x, z
        if prev == (x, z): stuck += 1
        else: stuck = 0
        prev = (x, z)
        order = ['dz', 'dx'] if abs(dz) >= abs(dx) else ['dx', 'dz']
        if stuck >= 2: order = order[::-1]
        if stuck >= 4: order = ['dx', 'dz'] if stuck % 2 else ['dz', 'dx']; dx, dz = (dx or 1), (dz or 1)
        ax = order[0]
        if ax == 'dz' and abs(dz) > tol: s.press('UP' if dz < 0 else 'DOWN', 0.2, hold=min(0.6, abs(dz) / 80))
        elif ax == 'dx' and abs(dx) > tol: s.press('LEFT' if dx < 0 else 'RIGHT', 0.2, hold=min(0.6, abs(dx) / 80))
        elif abs(dx) > tol: s.press('LEFT' if dx < 0 else 'RIGHT', 0.2, hold=0.3)
        else: s.press('UP' if dz < 0 else 'DOWN', 0.2, hold=0.3)
    return position(m, g)[:3]


def call_function(g: 'Gdb', sym: dict, name: str, args=(), timeout=5.0, trap=0x08000200):
    """DIAGNOSTIC ONLY (never natural play): run one game function from a halted CPU through the GDB stub, then restore every register.
    Used to request an encounter directly when walking is not the thing under test.  Results must be labelled 'diagnostic starting condition'."""
    g.halt()
    saved = g._cmd('g'); n = len(saved) // 8
    entry = sym[name]; entry = entry[0] if isinstance(entry, tuple) else entry; thumb = entry & 1
    regs = [int.from_bytes(bytes.fromhex(saved[i * 8:i * 8 + 8]), 'little') for i in range(n)]
    cpsr_i = 16 if n <= 17 else n - 1
    def P(i, v): assert g._cmd(f'P{i:x}=' + v.to_bytes(4, 'little').hex()) == 'OK', i
    for i, a in enumerate(args): P(i, a & 0xffffffff)
    P(14, trap | 1 if thumb else trap)
    cp = regs[cpsr_i]; cp = (cp | 0x20) if thumb else (cp & ~0x20)
    for ci in (cpsr_i, 25, 16):
        if g._cmd(f'P{ci:x}=' + cp.to_bytes(4, 'little').hex()) == 'OK': break
    P(15, entry & ~1)
    g._cmd(f'Z0,{trap:x},{2 if thumb else 4}')
    g.s.settimeout(0.2)
    try:
        while g.s.recv(4096): pass
    except OSError: pass
    g.s.settimeout(5.0)
    g.s.sendall(b'$c#63')
    t0 = time.time(); stopped = False
    g.s.settimeout(0.5)
    while time.time() - t0 < timeout:
        try:
            if g.s.recv(4096): stopped = True; break
        except OSError: pass
    g.s.settimeout(5.0)
    if not stopped: g.halt()
    else:
        g.s.sendall(b'+')
    pc = int(g._cmd('p f')[:8], 16); pc = int.from_bytes(bytes.fromhex(g._cmd('p f')[:8]), 'little')
    stopped = stopped and (pc & ~1) == (trap & ~1)
    g._cmd(f'z0,{trap:x},{2 if thumb else 4}')
    for i in range(16): g._cmd(f'P{i:x}=' + regs[i].to_bytes(4, 'little').hex())
    for ci in (cpsr_i, 25, 16):
        if g._cmd(f'P{ci:x}=' + regs[cpsr_i].to_bytes(4, 'little').hex()) == 'OK': break
    return stopped
