"""Repair the chapel's severed altar/pew fragments with complete local art.
Keep the altar, damage, all old traversable cells and both exit triggers.
"""
from pathlib import Path
from types import SimpleNamespace
import sys
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
import assetforge as af
s=m.Source.get('map_harmel_chapel'); assert (s.W,s.H)==(16,26)
p=Path('games/tbs/src/map')/s.dir
old=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
layers=[a.copy() for a in old]
def copy(x,y,sx,sy):
 for li in range(3):layers[li][y*s.W+x]=old[li][sy*s.W+sx]
# Four severed altar tiles in the rear nave: complete pew pairs, not
# portions of the original altar; each existing blocked footprint stays solid.
for x,sx in [(3,3),(4,4),(11,3),(12,4)]:copy(x,16,sx,7)
# Remove the half pew behind them and recover a complete undamaged floor.
for x in (10,11,12):copy(x,19,x,15)
# Preserve scorched floor and the unique altar, but eliminate the
# stray rug-edge fragments along the two central aisles at rows 8–10.
for y in (8,9,10):
 for x in (6,9):copy(x,y,x,13)
# Existing altar/actor/exit placements and all old walkable cells survive.
a={i for i,c in enumerate(old[0]) if c[1] in (0,1)}
b={i for i,c in enumerate(layers[0]) if c[1] in (0,1)}
assert a<=b
assert [(i,c) for i,c in enumerate(old[0]) if c[1] not in (0,255)]==[(i,c) for i,c in enumerate(layers[0]) if c[1] not in (0,255)]
assert af._connected({(i%s.W,i//s.W) for i in b})
fill=m.viewer.hexcell((p/'map.txt').read_text().splitlines()[0].split('fill:')[1],True)
(p/'map.txt').write_text(m.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill))
print('reachable',len(a),len(b),'changed packed cells',sum(a!=b for x,y in zip(old,layers) for a,b in zip(x,y)))
