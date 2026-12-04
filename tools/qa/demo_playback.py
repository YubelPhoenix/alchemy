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
        # The diagnostic ROM starts the Wraith fight itself (debug preset 0).
        time.sleep(12); shot('battle-start')
        step = lambda key, note, wait=0.8: (press(key, wait, note), shot(note.split(':')[0].replace(' ', '-')))
        # Round 1: Isaac and Garet unleash their first Djinni (to standby).
        step('A', 'fight')
        for who in ('Isaac', 'Garet'):
            step('RIGHT', f'{who}-psy: cursor'); step('RIGHT', f'{who}-djinn: cursor')
            step('A', f'{who}-djinn-open'); step('A', f'{who}-djinni-pick'); step('A', f'{who}-confirm')
        step('A', 'ivan-attack'); step('A', 'ivan-target')
        step('A', 'mia-attack'); step('A', 'mia-target')
        film('round1', 30)
        # Round 2: Isaac summons Twin Pyre (first while affordable); Garet
        # casts Cinder Spiral (taught last, reached by wrapping up the list).
        step('A', 'fight2')
        for i in range(3): step('RIGHT', f'isaac-cmd{i}: cursor')
        step('A', 'summon-open'); step('A', 'summon-pick'); step('A', 'summon-confirm')
        step('RIGHT', 'garet-psy: cursor'); step('A', 'psy-open'); step('UP', 'psy-last')
        step('A', 'psy-pick'); step('A', 'psy-target')
        step('A', 'ivan2-attack'); step('A', 'ivan2-target')
        step('A', 'mia2-attack'); step('A', 'mia2-target')
        film('round2', 45)
        shot('after')
    finally:
        s.stop()
        (out / 'steps.json').write_text(json.dumps(dict(evidence='diagnostic native gameplay', steps=log), indent=1))


if __name__ == '__main__':
    main()
