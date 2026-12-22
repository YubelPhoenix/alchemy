"""Regression cases for edgescan: the author's reported Nythera defects (21 December 2026)."""
import sys, warnings; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); warnings.simplefilter('ignore')
import core, edgescan, sim
ROOT = str(HERE.parents[2]); STARTS = [(11, 52), (32, 17), (30, 26), (6, 27), (30, 35), (6, 16), (26, 19)]

def test_nythera_reported_defects():
    m = core.Map(ROOT, 'Field_FabMoonlightVillage'); r = edgescan.scan(m, STARTS); seen, _ = sim.reach(m, STARTS, strict=False)
    assert not r['slope'], 'a slope under flat-looking ground'
    for z in range(18, 25):                                   # the path is level with the inn yard, edge to edge
        for a, b in ((26, 27), (27, 28)):
            if z >= 19 and z < 24: assert sim.edge(m, a, z, 'E', False) and sim.edge(m, b, z, 'W', False), (a, z)
    for row in ((33, 35), (12, 14)):                          # posts and ropes of both bridges, on their true columns
        for z in row:
            for x in range(18, 27): assert (x, z) not in seen, (x, z)
    for z in (34, 13):
        for x in range(18, 26): assert sim.edge(m, x, z, 'E', False), (x, z)
    for x in range(18, 27):                                   # nothing of the near rope covers an actor in front of it
        for y in (33, 8): assert m.cells[(54 + y) * 128 + x][0] & 0xfff == 0
    left = [q for q in r['phantom'] if q['open'] >= .84 and 2 < q['cell'][0] < 39 and q['cell'][1] < 53 and not (18 <= q['cell'][0] <= 26 and q['cell'][1] in (12, 14, 33, 35))]
    assert not left, left

def test_save_safety_bitmap_matches_the_map():
    import exterior_walkable
    assert exterior_walkable.text() == exterior_walkable.INC.read_text()
