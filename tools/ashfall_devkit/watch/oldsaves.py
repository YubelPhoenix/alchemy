#!/usr/bin/env python3
"""Does a player's save still open on the new build? Loads each save the way a player does, untouched, looks that it lands in a real place with its people, and walks a few steps.
    oldsaves.py [SAVE ...]      or every .sav in the folder ASHFALL_SAVES; saves are never put in the repository; exit 1 when one does not open"""
import os, struct, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import play
def controlled(g):
    """Require input-correlated motion by the same visible party leader."""
    directions = [('LEFT', -1, 0), ('RIGHT', 1, 0), ('UP', 0, -1), ('DOWN', 0, 1)]
    hits = set()
    identity = None
    for _ in range(30):
        for key, dx, dz in directions:
            if not g.field() or g.busy() or g.windows():
                break
            lead = next((q for q in g.people() if q.seen and 0 <= q.id < 8), None)
            if lead is None:
                break
            here = (g.scene(), lead.id)
            if identity != here:
                hits.clear()
                identity = here
            g.hold([key], 24)
            g.advance(.2)
            if not g.field() or g.busy() or g.windows() or g.scene() != here[0]:
                break
            after = g.person(lead.id)
            if after and after.seen and (after.x-lead.x)*dx + (after.z-lead.z)*dz > 1:
                hits.add(key)
                if len(hits) >= 2:
                    return True
        if g.busy() or g.windows():
            g.press('A', .5)
        else:
            g.advance(.5)
    return False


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
        moved = controlled(g)
        return moved, f'{where}, ' + ('party control verified' if moved else 'party control unconfirmed')
    finally: g.stop()
def main(a):
    saves = [Path(p) for p in a] or sorted(Path(os.environ.get('ASHFALL_SAVES', '/nowhere')).glob('*.sav')); bad = 0
    for p in saves: ok, why = opens(p); bad |= not ok; print('ok     ' if ok else 'LOOK AT', p.name, '-', why)
    if not saves:
        print('no saves were given')
        return 1
    return bad
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
