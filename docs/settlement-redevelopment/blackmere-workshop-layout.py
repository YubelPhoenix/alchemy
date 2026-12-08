"""Recompose the Blackmere workshop with its existing compatible props.
Run on 23885de762 once. Keep actor, entry, exit, reward and map tables unchanged.
Use curated table and sack/crate art, not unreviewed automatic harvesting.
"""
from pathlib import Path
from types import SimpleNamespace
import sys, json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
import assetforge as af
s=m.Source.get('map_editor_blackmere_workshop')
p=Path('games/tbs/src/map/map_editor_blackmere_workshop/map.txt')
assert (s.W,s.H)==(20,17)
old=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
layers=[l[:] for l in old]
# Only clear complete decorative footprints; no walls, entrances, actors or triggers.
clear={(x,y) for x in range(4,8) for y in range(4,10)} | {(x,y) for x in range(6,8) for y in range(11,13)}
assert all(old[0][y*s.W+x][1] in (0,255) for x,y in clear)
for x,y in clear:
    for li in range(3): layers[li][y*s.W+x]=s.cell(li,8+x%2,4+y%2)
# Preserve central aisle and the artisan's standing/interacting cells.
reserved={(x,y) for x in range(8,12) for y in range(4,16)}
# A curated complete workbench and low supply props from the current compatible map.
# No cross-palette transfers and no new tile/metatile rows.
placed=[]
# For adjacent sacks/crates use a combined footprint, retaining their native images.
props=[('repair_bench',(6,11),2,2,(5,5)),('materials',(3,11),2,2,(5,8))]
# Limit the room mask to the connected interior, not the off-map void.
mask={(x,y) for y in range(4,16) for x in range(3,17) if layers[0][y*s.W+x][1]==0}
assert af._connected(mask)
for name,(sx,sy),w,h,(dx,dy) in props:
    blocked=[(a,b) for b in range(h) for a in range(w) if s.cell(0,sx+a,sy+b)[1]==255]
    prop=dict(cells=blocked,overhead=[],w=w,h=h)
    assert (dx,dy) in af.sites(prop,mask,reserved), (name,dx,dy)
    for b in range(h):
        for a in range(w):
            for li in range(3):layers[li][(dy+b)*s.W+dx+a]=s.cell(li,sx+a,sy+b)
    mask-={(dx+a,dy+b) for a,b in blocked}
    assert af._connected(mask)
    placed.append(dict(prop=name,source=(sx,sy,w,h),destination=(dx,dy)))
# Verify actor and approach, and every original special-behaviour cell.
assert {(11,9),(11,10),(9,15),(10,15)}<=mask
for i,a in enumerate(old[0]):
    if a[1] not in (0,255):assert layers[0][i]==a
header=p.read_text().splitlines()[0];fill=m.viewer.hexcell(header.split('fill:')[1],True)
p.write_text(header+'\n'+m.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill).split('\n',1)[1])
changed=sum(any(a[i]!=b[i] for a,b in zip(old,layers)) for i in range(s.W*s.H))
print(json.dumps(dict(map=s.ref,changed_cells=changed,placements=placed,connected_floor=len(mask),reserved_aisle=True),indent=2))
