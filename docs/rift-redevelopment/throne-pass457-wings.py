"""Expand existing throne hall into two asymmetrical side galleries.
Uses native local art and preserves original central encounter staging and exits.
Run once on the continuity checkpoint; no new scene, script or flags.
"""
from pathlib import Path
from types import SimpleNamespace
import sys,json
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
s=mapfab.Source.get('map_180'); p=Path('games/tbs/src/map/map_180/map.txt')
assert (s.W,s.H)==(50,45)
assert s.cell(0,9,18)==(1,0,0) and s.cell(0,32,28)==(1,0,0)
layers=[[s.cell(li,x,y) for y in range(s.H) for x in range(s.W)] for li in range(3)]
old=[l[:] for l in layers]; changed={}
def put(x,y,sx,sy,blocked=False):
    i=y*s.W+x
    assert old[0][i][1]==0,(x,y,old[0][i])
    for li in range(3):
        a=s.cell(li,sx,sy)
        layers[li][i]=(a[0],255 if li==0 and blocked else 0,a[2])
    changed[x,y]='wall' if blocked else 'floor'
# West gallery: a broad room opening onto the middle of the hall, with a
# broken shrine in the upper wall. East: a longer lower gallery, not mirrored.
for left,right,top,bottom,side in [(9,14,14,23,'west'),(26,32,23,32,'east')]:
    for y in range(top,bottom+1):
        for x in range(left,right+1):
            if y==top:
                put(x,y,15+(x-left)%3,2,True)
            elif y==bottom:
                put(x,y,15+(x-left)%3,32,True)
            elif (side=='west' and x==left) or (side=='east' and x==right):
                put(x,y,14 if side=='west' else 26,16+(y%3),True)
            else:
                put(x,y,15 if side=='west' else 25,16)
    # Native broken stones along perimeter; no collision change or doorway.
    if side=='west':
        put(left+1,top+2,15,13,True)
        put(left+2,bottom-2,16,12,True)
    else:
        put(right-1,top+2,15,24,True)
        put(right-2,bottom-2,16,23,True)
# Top and bottom pieces intentionally preserve original central cells, and all
# original exit/event behavior outside the edited wall/void rectangles.
for li in range(3):
    for i,(a,b) in enumerate(zip(old[li],layers[li])):
        if (i%s.W,i//s.W) not in changed: assert a==b
        if a[1] not in (0,255): assert a==b
header=p.read_text().splitlines()[0];fill=mapfab.viewer.hexcell(header.split('fill:')[1],True)
p.write_text(header+'\n'+mapfab.grid_text(SimpleNamespace(W=s.W,H=s.H,layers=layers),fill).split('\n',1)[1])
print(json.dumps({'map':'map_180','edited':len(changed),'floor':sum(v=='floor' for v in changed.values()),'walls':sum(v=='wall' for v in changed.values()),'central_scripted_route_untouched':True},indent=2))
