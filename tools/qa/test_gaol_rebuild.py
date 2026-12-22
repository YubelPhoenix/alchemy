"""The rebuilt Gaol (R664): every gate still opens what it opened, in the same order, and nothing can be walked around."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'tools/qa/collision'), str(ROOT/'tools/qa/map_graphics')]
import viewer, worldscan
SC = ROOT/'games/tbs/src/scene'; P = viewer.Project(str(ROOT)); C = (SC/'gaol.c').read_text(); STRIPS = (SC/'gaol_strips.inc').read_text(); DET = (SC/'gaol_detention.inc').read_text(); LOW = (SC/'gaol_service_lower.inc').read_text()
class Floor:
    def __init__(self, scene): self.d = P.load(worldscan.tables(str(ROOT))[scene][0]); self.g = [list(c) for c in self.d['cells']]
    def copy(self, x, y, w, h, dx, dy):
        for j in range(h):
            for i in range(w): self.g[(dy+j)*128+dx+i] = list(self.g[(y+j)*128+x+i])
        return self
    def strip(self, name):
        for r in re.findall(r'\{(\d+), (\d+), (\d+), (\d+), (\d+)\}', STRIPS.split(name+'[] = {')[1].split('};')[0]): x, y, w, a, b = map(int, r); self.copy(x, y, w, 1, a, b)
        return self
    def call(self, src, fn):
        for r in re.findall(r'CopyMetatileCellsRect\((\d+),(\d+),(\d+),(\d+),(\d+),(\d+)\)', src.split('static void '+fn+'(void) {')[1].split('\n}')[0]): self.copy(*map(int, r))
        return self
    def solid(self, x, z): b, s = self.g[z*128+x][1:]; return b == 255 or s != 0
    def reach(self, x, z):
        W, H = self.d['header'][2]//2, self.d['header'][3]//2; seen = {(x, z)}; q = [(x, z)]; assert not self.solid(x, z)
        while q:
            a, b = q.pop()
            for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                c = (a+i, b+j)
                if 0 <= c[0] < W and 0 <= c[1] < H and c not in seen and not self.solid(*c): seen.add(c); q.append(c)
        return seen
    def at(self, b): W, H = self.d['header'][2]//2, self.d['header'][3]//2; return [(x, z) for z in range(H) for x in range(W) if self.g[z*128+x][1] == b]
near = lambda seen, cells: any((x+i, z+j) in seen for x, z in cells for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
def door(name, n):
    m = re.search(r'\{%d,CONDITION_ALWAYS,(\d+),0,(\d+),' % n, (C+DET+LOW).split(name+'Entrances[]=')[1]); return int(m[1])//16, int(m[2])//16
def test_intake():
    f = Floor('GaolIntake'); s = f.reach(*door('intake', 1)); assert all(near(s, f.at(b)) for b in (50, 51, 52, 55)) and not set(f.at(2)) & s
    s = f.strip('sIntakeOpen').reach(*door('intake', 1)); assert set(f.at(2)) <= s and door('intake', 2) in s
def test_ward_selector_and_release():
    shut = Floor('GaolWard'); s = shut.reach(*door('ward', 1)); W = lambda f, b: near(f, shut.at(b))
    assert W(s, 50) and W(s, 52) and not W(s, 51) and not W(s, 53) and not set(shut.at(2)) & s
    e = Floor('GaolWard').strip('sWardEast').reach(*door('ward', 1)); assert W(e, 51) and W(e, 53) and W(e, 55) and not W(e, 50) and not set(shut.at(2)) & e
    w = Floor('GaolWard').strip('sWardEast').strip('sWardWest').reach(*door('ward', 1)); assert w == s
    r = Floor('GaolWard').strip('sWardRelease').strip('sWardBoth').reach(*door('ward', 1)); assert W(r, 50) and W(r, 53) and set(shut.at(2)) <= r and set(shut.at(3)) <= r and door('ward', 3) in r
def test_archive():
    f = Floor('GaolArchive'); s = f.reach(*door('archive', 1)); assert all(near(s, f.at(b)) for b in (50, 51, 52)) and not near(s, f.at(53)); assert near(f.strip('sArchiveOpen').reach(*door('archive', 1)), f.at(53))
def test_service_order():
    pos = lambda i: tuple(int(v)//16 for v in re.findall(r'PIXELS\((\d+)\),0,PIXELS\((\d+)\)', LOW.split('serviceLowerActors[]={')[1])[i]); f = Floor('GaolServiceLower'); s = f.reach(*door('serviceLower', 1))
    assert near(s, [pos(0)]) and near(s, [pos(3)]) and not near(s, [pos(5)]) and not set(f.at(2)) & s                       # the counterweight first; the ram is behind its gate
    a = f.call(LOW, 'GaolService_OpenGate').reach(*door('serviceLower', 1)); assert near(a, [pos(5)]) and near(a, [pos(6)]) and not near(a, [pos(7)])
    b = f.call(LOW, 'GaolService_OpenInfirmary').reach(*door('serviceLower', 1)); assert not near(b, [pos(7)]) and all(not f.solid(x, z) for x, z in ((6, 19), (7, 19)))
    c = f.call(LOW, 'GaolService_OpenSupplyWing').reach(*door('serviceLower', 1)); assert near(c, [pos(7)]) and near(c, [pos(8)])
    d = f.call(LOW, 'GaolService_OpenEastShortcut').reach(*door('serviceLower', 1)); assert set(f.at(2)) <= d
def test_things_are_pushed_over_open_floor():
    f = Floor('GaolServiceLower'); x, z = (int(v)//16 for v in re.search(r'GAOL_WEIGHT_ACTOR,(\d+),(\d+)', LOW).groups()); g = [int(v) for v in re.search(r'WeightMoved.*?/16==(\d+) && p->z\.part\.pixel/16==(\d+)', LOW, re.S).groups()]
    assert g == [x+2, z] and all(not f.solid(x+i, z) for i in range(-1, 4))
    x, z = (int(v)//16 for v in re.search(r'GAOL_EAST_SUPPORT_ACTOR,(\d+),(\d+)\);\n  Event', LOW).groups()); g = [int(v) for v in re.search(r'INFIRMARY_ESCORTED\) && p->x\.part\.pixel/16==(\d+) && p->z\.part\.pixel/16==(\d+)', LOW).groups()]; assert g == [x+1, z] and not f.solid(*g)
def walk(f, pts):
    for (a, b), (c, d) in zip(pts, pts[1:]):
        assert a == c or b == d
        for i in range(max(abs(c-a), abs(d-b))//16+1): x = a+(16*i if c > a else -16*i if c < a else 0); z = b+(16*i if d > b else -16*i if d < b else 0); assert not f.solid(x//16, z//16), (x//16, z//16)
def test_scripted_walks_stay_on_floor():
    f = Floor('GaolDetention').call(DET, 'GaolDetention_OpenGate').call(DET, 'GaolDetention_OpenRescue'); start = tuple(map(int, re.search(r'PIXELS\((\d+)\),0,PIXELS\((\d+)\)', DET.split('detentionActors[]={')[1]).groups())); walk(f, [start]+[tuple(map(int, q)) for q in re.findall(r'WalkToAndWait\(DETENTION_PRISONER, (\d+), (\d+)\)', DET)])
    f = Floor('GaolServiceLower').call(LOW, 'GaolService_OpenGate').call(LOW, 'GaolService_OpenInfirmary'); walk(f, [tuple(map(int, q)) for q in re.findall(r'WalkToAndWait\(GAOL_SURVIVOR_ACTOR, (\d+), (\d+)\)', LOW)])
def test_detention_order():
    f = Floor('GaolDetention'); s = f.reach(*door('detention', 1)); him = [(9, 20)]; assert all(near(s, f.at(b)) for b in (50, 51, 52)) and not near(s, him)
    a = f.call(DET, 'GaolDetention_OpenGate').reach(*door('detention', 1)); assert near(a, him) and (39, 19) not in a
    b = f.call(DET, 'GaolDetention_OpenRescue').reach(*door('detention', 1)); assert near(b, [(39, 19)]); assert (39, 36) in f.call(DET, 'GaolDetention_OpenReturn').reach(*door('detention', 1))
