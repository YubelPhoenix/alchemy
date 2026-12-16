"""Reorganize the Blackmere ration depot using its compatible native-style supply props.
Run once against 23885de762. Preserve the clerk, special triggers and return entrance.
"""
from pathlib import Path
from types import SimpleNamespace
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
import assetforge as af
s=m.Source.get('map_editor_blackmeredepot')
p=Path('games/tbs/src/map/map_editor_blackmeredepot/map.txt')
assert (s.W,s.H)==(26,17)
old=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
layers=[l[:] for l in old]
# Scattered stock and its blocked footprint; no special triggers in these rectangles.
clear={(x,y) for x in range(4,9) for y in range(7,11)} | {(x,7) for x in (14,15)}
assert all(old[0][y*s.W+x][1] in (0,255) for x,y in clear)
for x,y in clear:
    for li in range(3):layers[li][y*s.W+x]=s.cell(li,8+x%2,4+y%2)
reserved={(x,y) for x in range(9,14) for y in range(4,16)}
mask={(x,y) for y in range(4,16) for x in range(3,24) if layers[0][y*s.W+x][1]==0}
assert af._connected(mask)
placements=[]
for name,(sx,sy),(dx,dy) in [('west_packing_bay',(15,11),(6,8)),('east_stock_bay',(15,11),(18,8))]:
    blocked=[(a,b) for b in range(2) for a in range(2) if s.cell(0,sx+a,sy+b)[1]==255]
    prop=dict(cells=blocked,overhead=[],w=2,h=2)
    assert (dx,dy) in af.sites(prop,mask,reserved),(name,dx,dy)
    for b in range(2):
        for a in range(2):
            for li in range(3):layers[li][(dy+b)*s.W+dx+a]=s.cell(li,sx+a,sy+b)
    mask-={(dx+a,dy+b) for a,b in blocked}
    assert af._connected(mask)
    placements.append(dict(prop=name,source=(sx,sy,2,2),destination=(dx,dy)))
assert {(11,9),(11,10),(11,11),(9,15),(10,15)}<=mask
for i,a in enumerate(old[0]):
    if a[1] not in (0,255):assert layers[0][i]==a
header=p.read_text().splitlines()[0];fill=m.viewer.hexcell(header.split('fill:')[1],True)
p.write_text(header+'\n'+m.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill).split('\n',1)[1])
changed=sum(any(a[i]!=b[i] for a,b in zip(old,layers)) for i in range(s.W*s.H))
print(json.dumps(dict(map=s.ref,changed_cells=changed,placements=placements,connected_floor=len(mask),reserved_aisle=True),indent=2))
