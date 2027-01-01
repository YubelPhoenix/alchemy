"""Source regressions: Nythera collision, covered actor cells, puzzle topology.

The author has reviewed the exact remaining exterior scan candidates; approve.py enforces the recorded map digest.
This test does not grant an approval or replace native traversal.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
COLLISION = ROOT / "tools/qa/collision"
sys.path.insert(0, str(COLLISION))
import core
import edgescan
import hidden

def test_nythera_collision():
    with tempfile.TemporaryDirectory() as tmp:
        results = []
        for group in ("Moonlight", "Nythera"):
            out = pathlib.Path(tmp) / (group + ".json")
            subprocess.run([sys.executable, str(COLLISION / "worldscan.py"), "--only", group, "--json", str(out)], cwd=ROOT, check=True)
            results.extend(json.loads(out.read_text()))
    assert len(results) == 10
    for r in results:
        assert "skipped" not in r, r
        for key in ("blocked_entrance", "walk_off_edge", "same_level_wall", "hidden_slope", "one_way"):
            assert not r[key], (r["scene"], key, r[key])
        if r["scene"] != "NorthroadMoonlightVillage":
            assert not r["phantom"], r
        if r["scene"] != "NorthroadNytheraReflection":
            assert not r["unreached_events"], r
    ext = core.Map(str(ROOT), "Field_FabMoonlightVillage")
    assert not hidden.scan(ext.d), "exterior actor layer regression"
    # Rounded shoreline makes these two former water cells dry, flat
    # ground. They are not part of the 27 author-approved tree/rail cells.
    shoreline = ((16,28), (18,29))
    for x,z in shoreline:
        assert ext.cell(x,z)["behavior"] == 0, ("new dry shoreline blocks walking", x,z)
    ext_report = next(r for r in results if r["scene"] == "NorthroadMoonlightVillage")
    assert not set(shoreline) & {tuple(q["cell"]) for q in ext_report["phantom"]}

    src = (ROOT / "games/tbs/src/scene/nythera_scene_tables.inc").read_text()
    for r in results:
        if "Moonlight" not in r["scene"]: continue
        m = core.Map(str(ROOT), r["map"])
        body = re.search(r"struct ActorTemplate s" + r["scene"] + r"Actors\[\]\s*=\s*\{(.*?)\n\};", src, re.S)
        if body:
            for x,z in re.findall(r"PIXELS\((\d+)\),\s*PIXELS\(0\),\s*PIXELS\((\d+)\)", body[1]):
                assert m.kind(m.cell(int(x)//16, int(z)//16)) != "blocked", (r["scene"], x,z)
    # The chest and next floor must remain locked at initial arrival, but
    # become reachable after the real scene's grid-copy mechanism sequence.
    m = core.Map(str(ROOT), "Field_FabNytheraReflection")
    start = (152//16,392//16)
    def goals():
        seen = edgescan.reach(m,[start])
        chest = [(x,z) for z in range(m.gz1) for x in range(m.gx1) if m.cell(x,z)["behavior"] == 100]
        assert len(chest) == 1
        adjacent = any((chest[0][0]+dx,chest[0][1]+dz) in seen for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)))
        return adjacent,any(m.cell(*v)["behavior"] == 2 for v in seen)
    assert goals() == (False,False)
    source = (ROOT / "games/tbs/src/scene/nythera_gates.inc").read_text().split("static void Northroad_OpenSpillwayGate")[0]
    copies = re.findall(r"MapGrid_CopyCells\((\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\)", source)
    assert copies
    cells = list(m.d["cells"])
    for rect in copies:
        sx,sz,w,h,dx,dz = map(int,rect)
        for y in range(h):
            cells[(dz+y)*128+dx:(dz+y)*128+dx+w] = cells[(sz+y)*128+sx:(sz+y)*128+sx+w]
    m.d["cells"] = m.cells = cells
    m._art = None
    assert goals() == (True,True)

if __name__ == "__main__":
    test_nythera_collision()
    print("Nythera source collision, actor layering and puzzle state regression passed.")
