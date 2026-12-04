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
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    log, n = [], [0]
    s = Session(Path(a.appdir), Path(a.rom), out / 'session', isolate=False).start()

    def shot(label):
        n[0] += 1; p = out / f'{n[0]:03d}-{label}.png'; s.frame(p); log.append(dict(shot=p.name))

    def press(key, wait=0.6, note=''):
        s.press(key, wait); log.append(dict(press=key, note=note))

    def film(name, seconds, fps=8):
        frames = []
        for _ in range(int(seconds * fps)):
            frames.append(s.frame()); time.sleep(1 / fps)
        frames[0].save(out / f'{name}.gif', save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0)
        for i in range(0, len(frames), max(1, len(frames) // 6)):
            frames[i].save(out / f'{name}-{i:03d}.png')
        log.append(dict(film=f'{name}.gif', frames=len(frames)))

    def menu_up():
        px = s.frame().getpixel((185, 153))[:3]
        return px[0] < 60 and px[1] > 80 and px[2] > 120

    def wait_menu(label, timeout=40):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if menu_up(): time.sleep(0.4); shot(label); return True
            time.sleep(0.25)
        shot(label + '-timeout'); log.append(dict(timeout=label)); return False

    try:
        # The diagnostic ROM starts the Wraith fight itself (debug preset 0,
        # one Venus and one Mars Djinni on standby). Each command waits for
        # the command box to be drawn.
        wait_menu('fight-menu'); press('A', 1.0, 'Fight')
        wait_menu('isaac-commands')
        for _ in range(3): press('RIGHT', 0.5, 'Isaac: toward Summon')
        shot('isaac-on-summon'); press('A', 1.2, 'open Summon'); shot('summon-list')
        press('A', 1.2, 'Twin Pyre'); shot('after-summon-pick')
        wait_menu('garet-commands')
        press('RIGHT', 0.5, 'Garet: Psynergy'); press('A', 1.2, 'open Psynergy'); shot('psynergy-list')
        press('UP', 0.8, 'wrap to last'); shot('psynergy-last')
        press('A', 1.2, 'Cinder Spiral'); shot('cinder-target'); press('A', 1.2, 'target')
        wait_menu('ivan-commands'); press('A', 1.0, 'Ivan: Attack'); press('A', 1.2, 'target')
        wait_menu('mia-commands'); press('A', 1.0, 'Mia: Attack'); press('A', 1.2, 'target')
        film('round1', 50)
        shot('after')
    finally:
        s.stop()
        (out / 'steps.json').write_text(json.dumps(dict(evidence='diagnostic native gameplay', steps=log), indent=1))


if __name__ == '__main__':
    main()
