"""Preserve native physical layer offsets; validate the scoped Eventforge body."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/ashfall_devkit/scene')]
import mapfab,eventforge

def test_exact_grid_preservation():
    p='games/tbs/src/map/map_180/map.txt'
    old=subprocess.check_output(['git','show','fbf22227bb:'+p],cwd=ROOT,text=True).splitlines()
    new=subprocess.check_output(['git','show','a7685d7459:'+p],cwd=ROOT,text=True).splitlines()
    assert len(old)==len(new) and old[0]==new[0]
    diff=[]
    for y,(a,b) in enumerate(zip(old[1:],new[1:])):
        a,b=a.split(),b.split();assert len(a)==len(b)
        diff.extend((x,y,c,d) for x,(c,d) in enumerate(zip(a,b)) if c!=d)
    assert len(diff)==53
    assert all(16<=x<25 and 10<=y<33 and a=='40f2:0:0' and b=='410d:0:0' for x,y,a,b in diff)
    s=mapfab.Source.get('map_180');assert s.offs==[(0,0),(0,45),(50,0)]
    assert s.d['mt'][269]==tuple((e&0xfff)|0x1000 for e in s.d['mt'][242]) or list(s.d['mt'][269])==[(e&0xfff)|0x1000 for e in s.d['mt'][242]]

def test_rebuke_eventforge_guard_and_corridor():
    ev=json.loads((ROOT/'docs/rift-redevelopment/throne-pass459-rebuke-beats.json').read_text())
    s=mapfab.Source.get('map_180')
    def walkable(x,z):return s.cell(0,x//16,z//16)[1:]==(0,0)
    assert all(walkable(x,152) for x in range(376,393))
    assert not eventforge.check(ev,walkable=walkable)
    code=(ROOT/'games/tbs/src/scene/umbral_rift.c').read_text()
    expected=eventforge.to_c(ev).split('  Event_Start();\n')[1].split('  Event_End();')[0].replace('PIXELS(352), -1,', 'PIXELS(352), PIXELS(12),')
    guard='Actor_Get(ACTOR_PARTY_LEADER)->x.part.pixel < 352 ||\n      Actor_Get(ACTOR_PARTY_LEADER)->z.part.pixel < 112 ||\n      Actor_Get(ACTOR_PARTY_LEADER)->z.part.pixel > 192) {\n'
    assert guard+''.join('  '+ln+'\n' for ln in expected.splitlines())+'  }' in code
