"""Round116 authored Archive preservation and scope; historical snapshot remains separately recoverable."""
from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab as m
BASE='f06072891d88d49b0183070eb4e01fa5e8b3af43'
D='games/tbs/src/map/fab_rift_archive/'
def old(p):return subprocess.check_output(['git','show',BASE+':'+p],cwd=ROOT,text=True)
def test_locked_cells_and_original_walkability():
    a=m.parse_grid(old(D+'map.txt'),38,38);b=m.parse_grid((ROOT/(D+'map.txt')).read_text(),48,38)
    spec=json.loads((ROOT/'docs/rift-redevelopment/archive-pass459-round116.json').read_text())
    for x0,y0,w,h in spec['locked']:
        for l in range(3):
            for y in range(y0,y0+h):
                for x in range(x0,x0+w):assert a[l][y*38+x]==b[l][y*48+x]
    assert all(b[0][y*48+x][1] in (0,1) for y in range(38) for x in range(38) if a[0][y*38+x][1] in (0,1))
    def events(c,w):return [(i%w,i//w,t[1]) for i,t in enumerate(c) if 1<=t[1]<=239]
    assert events(a[0],38)==events(b[0],48)==[(17,37,1),(18,37,1),(19,37,1),(20,37,1)]
def test_original_table_prefix():
    a=old(D+'metatiles.tsv').splitlines();b=(ROOT/(D+'metatiles.tsv')).read_text().splitlines();assert b[:len(a)]==a
    assert (ROOT/(D+'shapes.tsv')).read_text()==old(D+'shapes.tsv')
def test_archive_only_scene_change():
    p='games/tbs/src/scene/umbral_rift.c';a=old(p);i=a.index('static struct ActorTemplate sUmbralArchiveActors[] = {');j=a.index('};',i)+2
    assert a[i:j].count('PIXELS(440), 0, PIXELS(216)')==1
    assert subprocess.check_output(['git','show','9113d30f04:'+p],cwd=ROOT,text=True)==a[:i]+a[i:j].replace('PIXELS(440), 0, PIXELS(216)','PIXELS(680), 0, PIXELS(216)')+a[j:]
