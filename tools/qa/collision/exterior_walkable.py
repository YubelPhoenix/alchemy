"""Regenerate Nythera's save-safety bitmap from the installed map, so a kept position on ground the map opens is honoured.
Usage: exterior_walkable.py [--check]"""
import re, sys, warnings; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); warnings.simplefilter('ignore')
import core, sim
ROOT = HERE.parents[2]; INC = ROOT / 'games/tbs/src/scene/nythera_exterior_walkable.inc'
STARTS = [(11, 52), (32, 17), (30, 26), (6, 27), (30, 35), (6, 16), (26, 19)]

def text():
    m = core.Map(str(ROOT), 'Field_FabMoonlightVillage'); seen, _ = sim.reach(m, STARTS, strict=False)
    ok = {c for c in seen if m.kind(m.cell(*c)) != 'event'}
    rows = ['  { ' + ', '.join('0x%02x' % sum(1 << b for b in range(8) if (i * 8 + b, z) in ok) for i in range(6)) + ' },' for z in range(54)]
    old = INC.read_text(); a = old.index('  { 0x'); b = old.index('};'); return old[:a] + '\n'.join(rows) + '\n' + old[b:]

if __name__ == '__main__':
    t = text()
    if '--check' in sys.argv: sys.exit(0 if t == INC.read_text() else 'nythera_exterior_walkable.inc does not match the map')
    INC.write_text(t)
