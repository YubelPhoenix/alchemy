#!/usr/bin/env python3
"""The player who does not do what is expected: comes near a scene or an optional fight, pokes at it, says no, walks away, opens the menu, comes back. (The author, 24 December 2026: "in tunnel ruins
if you dont fight ??? an examine the endless stair crack ivans mugshot lingers".) Whenever the game says that nothing is going on, no box and no face may be on the screen, and he must be able to move.
    leaveearly.py [NAME ...]      the places are in leaveearly.json; exit 1 when something is left behind"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from play import Game
def quiet(g, say):
    """nothing is going on: is the screen clear, now and half a second later?"""
    if g.busy() or not g.field(): return
    n = g.windows()
    if n:
        g.advance(.6)
        if not g.busy() and g.windows(): say(f'{g.windows()} window(s) still up with nothing going on')
def visit(spec):
    found = []; g = Game(spec['scene'], spec['entrance'], spec['at'], on=spec.get('on', ()), off=[0x160, *spec.get('off', ())]); step = ['']
    say = lambda t: found.append(f'after {step[0]}: {t}')
    try:
        g.advance(1.5); g.save_state()
        for pace in (1.1, .35, .12):                                     # an ordinary reader, a quick one, and one who holds the button
            for answer in ('A', 'B'):
                step[0] = f'going up to it, pressing {answer} every {pace} s'
                g.load_state(); [g.hold([k], n) for k, n in spec['go']]
                g.press('A', .1); spoke = False
                for _ in range(int(40/max(pace, .3))):
                    spoke |= g.box() is not None or g.portrait() is not None; g.press(answer, pace); quiet(g, say)
                    if g.scene() != spec['scene']: return found+[f'after {step[0]}: he was taken to {g.scene()}'] if answer == 'B' else found
                    if not g.busy(): break
                g.advance(.5); quiet(g, say)
                if not spoke and pace > 1: say('nothing was said: is he standing in the right spot?')
                if g.busy(): say('it never lets go'); continue
                step[0] = 'walking away'; a = g.person(0)
                for k, n in spec['back']: g.hold([k], n)
                b = g.person(0); quiet(g, say)
                if (round(a.x), round(a.z)) == (round(b.x), round(b.z)): say('he cannot walk')
                step[0] = 'opening the menu and closing it'; g.press('START', .8); g.press('B', .5); g.press('B', .8); quiet(g, say)
        return found
    finally: g.stop()
def main(a):
    specs = json.loads((HERE/'leaveearly.json').read_text()); bad = 0
    for n in a or specs: f = visit(specs[n]); bad |= bool(f); print('ok     ' if not f else 'LOOK AT', n, *('\n   '+x for x in dict.fromkeys(f)))
    return bad
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
