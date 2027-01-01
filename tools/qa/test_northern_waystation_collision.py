"""Source-bound regression for the Northern Waystation and its three interiors."""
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
import hidden

def test_northern_waystation():
    src=(ROOT/"games/tbs/src/scene/northroad_scene_tables.inc").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("Waystation", "Refuge", "Storehouse", "Home"):
            out=pathlib.Path(tmp)/(name+".json")
            subprocess.run([sys.executable,str(COLLISION/"worldscan.py"),"--only","Northroad"+name,"--json",str(out)],cwd=ROOT,check=True)
            results=json.loads(out.read_text())
            r=next(r for r in results if r["scene"]=="Northroad"+name)
            assert "skipped" not in r,r
            for key in ("blocked_entrance","walk_off_edge","unreached_events","same_level_wall","hidden_slope","phantom","one_way"):
                assert not r[key],(r["scene"],key,r[key])
            m=core.Map(str(ROOT),r["map"])
            assert not hidden.scan(m.d),r["scene"]
            body=re.search(r"struct ActorTemplate sNorthroad"+name+r"Actors\[\]\s*=\s*\{(.*?)\n\};",src,re.S)
            assert body,name
            for x,z in re.findall(r"PIXELS\((\d+)\),\s*PIXELS\(0\),\s*PIXELS\((\d+)\)",body[1]):
                assert m.kind(m.cell(int(x)//16,int(z)//16))!="blocked",(name,x,z)
if __name__=="__main__":
    test_northern_waystation()
    print("Northern Waystation source collision and layer regression passed (native verification pending).")
