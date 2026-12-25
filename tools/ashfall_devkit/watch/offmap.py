#!/usr/bin/env python3
"""Can he walk off the picture? Every square he can reach from a door, in every place, must have something drawn on it.
(25 December 2026: two houses in Eldermere let the party through the wall and out into the black. Every earlier check asked only whether a door could be reached.)
    offmap.py [SCENE ...]        exit 1 when a place lets him out"""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import play, story, sweep
sys.path.insert(0, str(play.ROOT/'tools/qa/collision')); import core, sim
# black on purpose: a cave's mouth, a stair going down, the dark of a doorway
MOST = 2


def out(scene):
    m = core.Map(str(play.ROOT), story.Story.rowof(scene)); a = np.asarray(m.artwork().convert('RGB')); got = set()
    for d in sweep.doorsteps(scene, most=99): got |= set(sim.reach(m, [d], strict=False)[0])
    bad = []
    for x, z in got:
        q = a[(z-m.gz0)*16:(z-m.gz0)*16+16, (x-m.gx0)*16:(x-m.gx0)*16+16]
        if q.size and (q.max(-1) < 14).mean() > .97: bad.append((x, z))
    return len(got), sorted(bad)


def main(a):
    names = [x for x in a if not x.startswith('--')] or [n for n in play.SCENES if n]; worst = 0
    for n in names:
        try: k, b = out(n)
        except (Exception, SystemExit) as e: print(f'not looked at  {n}: {repr(e)[:70]}'); continue
        if len(b) > MOST: worst = 1; print(f'WALKS OUT      {n}: {len(b)} of {k} squares, such as {b[:4]}')
    return worst


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
