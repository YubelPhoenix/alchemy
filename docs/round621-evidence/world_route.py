"""Conservative native terrain route, no edits to Claude's world data."""
import sys, json
from pathlib import Path
from collections import deque
import numpy as np
from scipy.ndimage import minimum_filter
ROOT=Path.cwd()
sys.path[:0]=['tools/ashfall_devkit/worldforge','tools/ashfall_devkit/runner']
from native import cell_collision
from naval_extended_world import ExtendedTerrain
rows=[r.split() for r in Path('games/tbs/src/map/lower_world/blocks.tsv').read_text().splitlines()]
w=np.empty((2,224,288),np.int64)
for bank in range(2):
    for y in range(14):
        for x in range(18):
            r,c=divmod(bank*252+y*18+x,32)
            w[bank,y*16:(y+1)*16,x*16:(x+1)*16]=[[int(v,16) for v in rr[c*16:c*16+16]] for rr in rows[r*16:r*16+16]]
v=cell_collision(ExtendedTerrain(ROOT,block_rows=656),w[0],w[1]).transpose(0,2,1,3).reshape(1792,2304)
# No dry-land route through shoals (code 6); keep 8px buffer from solid terrain.
mask=minimum_filter(np.isin(v,[5,7,8,9,10,11,12]),size=5,mode='constant',cval=0)
def at(x,z): return (z//4,(x-5120)//4)
def xy(p): return [5120+p[1]*4,p[0]*4]
y,x=np.ogrid[:v.shape[0],:v.shape[1]]
for ix,iz in [(8448,4616),(8520,4068),(9280,4576),(8000,4144),(7896,3948),(8840,3972)]:
    iy,j=at(ix,iz); mask[(abs(y-iy)+abs(x-j))*4<24]=False
start,end=at(8476,4620),at(8812,3976)
assert mask[start] and mask[end]
q=deque([start]); prev={start:None}
while q:
    p=q.popleft()
    if p==end: break
    for a,b in [(0,1),(0,-1),(-1,0),(1,0)]:
        n=(p[0]+a,p[1]+b)
        if 760<=n[0]<1340 and 600<=n[1]<1200 and mask[n] and n not in prev: prev[n]=p;q.append(n)
assert end in prev
path=[end]
while prev[path[-1]] is not None:path.append(prev[path[-1]])
path.reverse()
# Greedy farthest axis-aligned clear segments, with direct clearance checks.
points=[]; i=0
while i<len(path)-1:
    j=i+1
    while j+1<len(path) and (path[j+1][0]==path[i][0] or path[j+1][1]==path[i][1]): j+=1
    points.append(xy(path[j]));i=j
print(json.dumps({'distance_px':(len(path)-1)*4,'waypoints':points},indent=2))
