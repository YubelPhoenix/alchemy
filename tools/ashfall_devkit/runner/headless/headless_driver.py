#!/usr/bin/env python3
"""Headless mGBA 0.10.5 backend for the Ashfall runner: the same emulator core as the Qt AppImage, driven
through mgba_host (libmgba) instead of Xvfb + X11 keys + the GDB stub.

API-compatible with qt_driver.Session / Gdb as the runner uses them (press, press_combo, frame, shot,
save_state, load_state, stop, work, gdb() -> read/halt/resume/write). Differences, all deliberate:
  * time is game time: `wait` and `hold` seconds become frames at 60 fps (advance()), so a scenario is
    frame-exact and repeatable, and runs as fast as the host allows;
  * reads see the bus between frames (the core is never running during a read);
  * the cartridge file is written explicitly by sync_save() (mGBA's own savedata clone);
  * no display, no ports: any number of sessions can run in parallel.
Evidence remains "diagnostic emulator, ordinary key input": keys are applied through the core's key
register exactly as a controller would, never by writing memory.
"""
import os, subprocess
from pathlib import Path

FPS = 60
KEYMASK = dict(A=1, B=2, SELECT=4, START=8, RIGHT=16, LEFT=32, UP=64, DOWN=128, R=256, L=512)


def host_path():
    p = os.environ.get('ASHFALL_MGBA_HOST') or str(Path(__file__).resolve().parent / 'out' / 'mgba_host')
    if not Path(p).is_file():
        raise FileNotFoundError(f'mgba_host not built: {p} (see headless/README.md)')
    return p


class HeadlessError(RuntimeError):
    pass


class HeadlessSession:
    def __init__(self, rom, work, save=None, host=None):
        self.rom, self.work = Path(rom).resolve(), Path(work).resolve()
        self.save = Path(save).resolve() if save else None
        self.host = host or host_path(); self.p = None; self.x = None; self.frames = 0
        # Every input change as [frame, key mask]: with the same ROM and cartridge the game is frame-exact, so this
        # timeline replays the run exactly (Campaignforge recorded routes).
        self.timeline = []; self._mask = 0

    def start(self):
        self.work.mkdir(parents=True, exist_ok=True)
        (self.work / 'qa.gba').write_bytes(self.rom.read_bytes())
        sav = self.work / 'qa.sav'
        if self.save:
            sav.write_bytes(self.save.read_bytes())       # a COPY: the supplied save is never modified
        elif sav.exists():
            sav.unlink()
        self.log = open(self.work / 'mgba.log', 'w')
        self.p = subprocess.Popen([self.host], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=self.log, text=True, bufsize=1, cwd=self.work)
        self._cmd(f'load {self.work / "qa.gba"} {sav}')
        return self

    def _cmd(self, line):
        if self.p is None or self.p.poll() is not None:
            raise HeadlessError('mgba_host is not running')
        self.p.stdin.write(line + '\n'); self.p.stdin.flush()
        r = self.p.stdout.readline().strip()
        if not r.startswith('ok'):
            raise HeadlessError(f'{line.split()[0]}: {r or "no reply"}')
        return r[3:]

    # -- time and input
    def run(self, frames):
        if frames > 0:
            self.frames = int(self._cmd(f'run {int(frames)}'))
        return self.frames

    def advance(self, seconds):
        return self.run(max(1, round(seconds * FPS)))

    def _keys(self, mask):
        if mask != self._mask:
            self.timeline.append([self.frames, mask]); self._mask = mask
        self._cmd(f'keys {mask}')

    def hold(self, names, frames):
        mask = 0
        for n in names:
            mask |= KEYMASK[n.upper()]
        self._keys(mask); self.run(max(1, frames)); self._keys(0)

    def replay_until(self, timeline, frame, pos=0):
        """Apply a recorded timeline from index `pos` up to session frame `frame`; returns the next index. Inputs go
        through the same key register as live play; nothing else is set."""
        while pos < len(timeline) and timeline[pos][0] <= frame:
            at, mask = timeline[pos]
            if at < self.frames:
                raise HeadlessError(f'route event at frame {at} is behind the session (frame {self.frames})')
            self.run(at - self.frames); self._keys(mask); pos += 1
        if frame > self.frames:
            self.run(frame - self.frames)
        return pos

    def press(self, name, wait=0.5, hold=0.12):
        self.hold([name], round(hold * FPS)); self.advance(wait)

    def press_combo(self, names, wait=0.5, hold=0.12):
        self.hold(names, round(hold * FPS)); self.advance(wait)

    # -- state
    def save_state(self, n=1):
        self._cmd(f'state_save {self.work / f"qa.ss{n}"}')

    def load_state(self, n=1):
        self._cmd(f'state_load {self.work / f"qa.ss{n}"}')

    def save_state_to(self, path):
        self._cmd(f'state_save {Path(path).resolve()}')

    def load_state_from(self, path):
        self._cmd(f'state_load {Path(path).resolve()}')

    def sync_save(self):
        """Write the cartridge file as the game last wrote it (call before reading qa.sav)."""
        return int(self._cmd(f'save_dump {self.work / "qa.sav"}'))

    def frame(self, path=None):
        from PIL import Image
        ppm = self.work / 'frame.ppm'; self._cmd(f'frame {ppm}')
        im = Image.open(ppm).convert('RGB'); im.load()
        if path:
            im.save(path)
        return im

    shot = frame

    def stop(self):
        if self.p and self.p.poll() is None:
            try:
                self.p.stdin.write('quit\n'); self.p.stdin.flush(); self.p.wait(5)
            except (BrokenPipeError, subprocess.TimeoutExpired):
                self.p.kill()
        if self.p:
            self.p.stdin.close(); self.p.stdout.close(); self.log.close()
        self.p = None

    def gdb(self, timeout=None):
        return HeadlessBus(self)

    def __enter__(self):
        return self.start()

    def __exit__(self, *a):
        self.stop()


class HeadlessBus:
    """The subset of qt_driver.Gdb the runner uses. The core only runs inside run(), so halt/resume are no-ops."""

    def __init__(self, session):
        self.s = session

    def read(self, addr, n):
        return bytes.fromhex(self.s._cmd(f'read {addr:#x} {n}'))

    def halt(self):
        pass

    def resume(self):
        pass

    def write(self, addr, data, allow=False):
        if not allow:
            raise PermissionError('memory writes are disabled (natural-play QA must not inject state)')
        self.s._cmd(f'write {addr:#x} {bytes(data).hex()}')

    def regs(self):
        raise NotImplementedError('registers are not exposed by the headless backend')
