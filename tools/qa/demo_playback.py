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

    try:
        # Down held from power-on opens the chooser instead of auto battles.
        time.sleep(1.5)
        s.x.key('Down', hold=6.0); log.append(dict(hold='DOWN', seconds=6, note='open debug battle chooser'))
        shot('chooser')
        press('A', 4.0, 'fight encounter with preset 0 (Isaac, Garet, Ivan, Mia)')
        shot('battle-start')
        # Round 1: Isaac and Garet release a Venus and a Mars Djinni (to standby).
        press('A', 1.0, 'Fight')
        for who in ('Isaac', 'Garet'):
            press('RIGHT', 0.4, f'{who}: Psynergy'); press('RIGHT', 0.4, f'{who}: Djinn')
            press('A', 0.8, 'open Djinn'); shot(f'{who.lower()}-djinn-list')
            press('A', 0.8, 'first Djinni'); press('A', 0.8, 'unleash/confirm'); press('A', 0.8, 'target')
        press('A', 0.8, 'Ivan: Attack'); press('A', 0.8, 'target')
        press('A', 0.8, 'Mia: Attack'); press('A', 0.8, 'target')
        film('round1', 25)
        # Round 2: Isaac calls Twin Pyre (listed first while affordable);
        # Garet casts Cinder Spiral (the last Psynergy, reached by wrapping up).
        shot('round2-start')
        press('A', 1.0, 'Fight')
        for _ in range(3): press('RIGHT', 0.4, 'Isaac: to Summon')
        press('A', 1.0, 'open Summon'); shot('summon-menu')
        press('A', 0.8, 'Twin Pyre'); press('A', 0.8, 'confirm')
        press('RIGHT', 0.4, 'Garet: Psynergy'); press('A', 1.0, 'open Psynergy')
        press('UP', 0.6, 'wrap to last'); shot('psynergy-menu')
        press('A', 0.8, 'Cinder Spiral'); press('A', 0.8, 'target')
        press('A', 0.8, 'Ivan: Attack'); press('A', 0.8, 'target')
        press('A', 0.8, 'Mia: Attack'); press('A', 0.8, 'target')
        film('round2', 40)
        shot('after')
    finally:
        s.stop()
        (out / 'steps.json').write_text(json.dumps(dict(evidence='diagnostic native gameplay', steps=log), indent=1))


if __name__ == '__main__':
    main()
