"""Static regression for the repaired Alderwatch map and door wiring.

The three roof candidates remain visible in the scanner; this test is not a
substitute for approve.py or author review.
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

def test_alderwatch_collision():
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "scan.json"
        subprocess.run([sys.executable, str(COLLISION / "worldscan.py"), "--only", "Alderwatch", "--json", str(out)], cwd=ROOT, check=True)
        results = {r["scene"]: r for r in json.loads(out.read_text())}
    names = ("", "Inn", "ItemShop", "Hall", "WestHome", "WeaponShop", "EastHome", "SouthHome", "RidgeHome")
    assert set(results) == {"Alderwatch" + n for n in names}
    actor_src = (ROOT / "games/tbs/src/scene/alderwatch_actor_tables.inc").read_text()
    for name, r in results.items():
        assert "skipped" not in r, r
        for key in ("blocked_entrance", "walk_off_edge", "same_level_wall", "one_way", "hidden_slope", "unreached_events"):
            assert not r[key], (name, key, r[key])
        expected = {(7, 23), (21, 32), (31, 21)} if name == "Alderwatch" else set()
        assert {tuple(q["cell"]) for q in r["phantom"]} <= expected, r
        m = core.Map(str(ROOT), r["map"])
        match = re.search(r"struct ActorTemplate s" + name + r"Actors\[\]\s*=\s*\{(.*?)\n\};", actor_src, re.S)
        if match:
            for x, z in re.findall(r"PIXELS\((\d+)\),\s*(?:0|PIXELS\(\d+\)),\s*PIXELS\((\d+)\)", match[1]):
                assert m.kind(m.cell(int(x)//16, int(z)//16)) != "blocked", (name, x, z)
    ext = core.Map(str(ROOT), results["Alderwatch"]["map"])
    assert ext.cell(19, 14)["behavior"] == 11
    tables = (ROOT / "games/tbs/src/scene/alderwatch_scene_tables.inc").read_text()
    assert "SCENE_EXIT(ALDERWATCH_RIDGE_HOME_DOOR, AlderwatchRidgeHome, 1)" in tables
    assert "SCENE_EXIT(1, Alderwatch, ALDERWATCH_RIDGE_HOME_RETURN)" in tables
    assert "312, 64, 248, FACING_SOUTH" in tables
    assert re.search(r"PIXELS\(168\), 0, PIXELS\(120\).*?/\* armor \*/", actor_src)
    scenes = (ROOT / "games/tbs/src/field/scenes.s").read_text()
    rows = re.findall(r"^\s*scene (\w+),", scenes, re.M)
    assert "AlderwatchRidgeHome" in rows and len(rows) == len(set(rows))

if __name__ == "__main__":
    test_alderwatch_collision()
    print("Alderwatch static collision and routing regression passed (native verification still pending).")
