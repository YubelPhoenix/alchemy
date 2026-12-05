#!/usr/bin/env python3
"""Play the demonstration Psynergy and summon on the diagnostic ROM in mGBA.

    python3 tools/qa/demo_playback.py --rom diag.gba --appdir squashfs-root --out evidence/

Evidence class: DIAGNOSTIC NATIVE GAMEPLAY. The diagnostic ROM (built with
-DASHFALL_DIAG_BATTLE) boots into Camelot's debug battle chooser; nothing
here is natural play and no save is used. Inputs are ordinary key presses.
Writes numbered screenshots, two GIFs and steps.json describing every input.
"""
import argparse, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ashfall_devkit/runner'))
from qt_driver import Session  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rom', required=True); ap.add_argument('--appdir', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--summon-down', type=int, default=0,
                    help='rows down the summon list: 0 Twin Pyre, 1 Mars, 2 Venus (vanilla regression)')
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    log, n = [], [0]
    s = Session(Path(a.appdir), Path(a.rom), out / 'session', isolate=False).start()

    def shot(label):
        n[0] += 1; p = out / f'{n[0]:03d}-{label}.png'; s.frame(p); log.append(dict(shot=p.name))

    def press(key, wait=0.6, note=''):
        s.press(key, wait); log.append(dict(press=key, note=note))

    def film(name, seconds, fps=8, advance_every=10):
        # Battle messages wait for A: press it about once a second meanwhile.
        frames = []
        for k in range(int(seconds * fps)):
            frames.append(s.frame()); time.sleep(1 / fps)
            if advance_every and k % advance_every == advance_every - 1:
                s.press('A', 0.0, 0.06)
        frames[0].save(out / f'{name}.gif', save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0)
        for i in range(0, len(frames), max(1, len(frames) // 6)):
            frames[i].save(out / f'{name}-{i:03d}.png')
        log.append(dict(film=f'{name}.gif', frames=len(frames)))

    def menu_up():
        px = s.frame().getpixel((185, 153))[:3]
        return px[0] < 60 and px[1] > 80 and px[2] > 120

    def portrait():
        f = s.frame(); return tuple(f.getpixel((x, 140))[:3] for x in (4, 10, 16, 22))

    def until_menu(label, timeout=60):
        # Intro and battle messages wait for A; the command box means input.
        t0 = time.time()
        while time.time() - t0 < timeout:
            for _ in range(6):
                if menu_up(): time.sleep(0.4); shot(label); return True
                time.sleep(0.25)
            press('A', 0.3, 'advance message')
        shot(label + '-timeout'); return False

    def next_member(previous, label, tries=4):
        # Confirm any remaining target prompt until the portrait changes.
        for _ in range(tries):
            time.sleep(0.8)
            if portrait() != previous: shot(label); return
            press('A', 0.3, 'confirm target')
        shot(label + '-stuck')

    try:
        # The diagnostic ROM starts the Wraith fight itself (debug preset 0,
        # one Venus and one Mars Djinni on standby, Cinder Spiral first in
        # Garet's Psynergy list).
        until_menu('fight-menu'); press('A', 1.2, 'Fight'); shot('isaac-commands')
        isaac = portrait()
        for _ in range(3): press('RIGHT', 0.5, 'Isaac: toward Summon')
        shot('isaac-on-summon'); press('A', 1.2, 'open Summon'); shot('summon-list')
        for _ in range(a.summon_down): press('DOWN', 0.5, 'next summon')
        shot('summon-chosen'); press('A', 1.0, 'summon')
        next_member(isaac, 'garet-commands'); garet = portrait()
        press('RIGHT', 0.5, 'Garet: Psynergy'); press('A', 1.2, 'open Psynergy'); shot('psynergy-list')
        press('A', 1.0, 'Cinder Spiral (first)'); shot('cinder-target'); press('A', 0.6, 'target')
        next_member(garet, 'ivan-commands'); ivan = portrait()
        press('A', 0.8, 'Ivan: Attack'); press('A', 0.4, 'target'); next_member(ivan, 'mia-commands'); mia = portrait()
        press('A', 0.8, 'Mia: Attack'); press('A', 0.4, 'target')
        film('round1', 70)
        shot('after')
    finally:
        s.stop()
        (out / 'steps.json').write_text(json.dumps(dict(evidence='diagnostic native gameplay', steps=log), indent=1))


if __name__ == '__main__':
    main()
