#!/usr/bin/env python3
"""Does a player's save still open on the new build? Loads each save the way a player does, untouched, looks that it lands in a real place with its people, and walks a few steps.
    oldsaves.py [SAVE ...]      or every .sav in the folder ASHFALL_SAVES; saves are never put in the repository; exit 1 when one does not open"""
import os, struct, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import play
def opens(sav):
    g = play.Game.__new__(play.Game); g.tmp = tempfile.TemporaryDirectory(); play.HeadlessSession.__init__(g, play.ROM, Path(g.tmp.name)/'run', sav); g.start()
    try:
        g.advance(6); [g.press('START', 1.5) for _ in range(2)]
        for _ in range(10):
            g.press('A', 1.2)
            if g.scene() not in ('Title', 'FileScreen'): break
        g.advance(4); where = g.scene()
        if where in ('Title', 'FileScreen'): return False, 'it stays on the title'
        if not g.field(): return False, f'{where}: nothing is loaded'
        lead = lambda: next((q for q in g.people() if q.seen), None); a = lead(); at = {(round(a.x), round(a.z))} if a else set()
        if not a: return False, f'{where}: nobody is there'
        for wait in range(30):                                          # a save may open on a scene that has to play out first
            for k in ('LEFT', 'RIGHT', 'UP', 'DOWN'):
                g.hold([k], 24); g.advance(.2); p = lead() or a
                if not g.busy(): at.add((round(p.x), round(p.z)))
            if len(at) > 2: break
            [g.press('A', .5) for _ in range(6)]
        return (len(at) > 2, f'{where}, '+('and he walks' if len(at) > 2 else 'but he cannot move'))
    finally: g.stop()
def main(a):
    saves = [Path(p) for p in a] or sorted(Path(os.environ.get('ASHFALL_SAVES', '/nowhere')).glob('*.sav')); bad = 0
    for p in saves: ok, why = opens(p); bad |= not ok; print('ok     ' if ok else 'LOOK AT', p.name, '-', why)
    if not saves: print('no saves were given')
    return bad
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
