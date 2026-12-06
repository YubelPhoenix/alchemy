#!/usr/bin/env python3
"""Static source audit of campaign entrance to candidate ocean dock routes.
No story triggers, scene exits, world changes or runtime approvals implied.
"""
import argparse
from collections import deque
import json
from pathlib import Path
import re
import numpy as np
from scipy.ndimage import label, minimum_filter
from naval_terrain import Terrain, ROOT
from naval_landmass import raster

# Candidate anchors selected from previous main-ocean survey, not approved docks.
PORTS = {
    'tolbi': ('WORLD_MAP_FROM_TOLBI_DOCKS', (4632, 1984), (0, 1)),
    'lalivero': ('WORLD_MAP_FROM_LALIVERO_WEST', (6008, 2768), (0, 1)),
    'kalay_control': ('WORLD_MAP_FROM_KALAY_EAST', (5816, 2568), (-1, 0)),
}

def entrances(root=ROOT):
    src=(root/'games/tbs/src/scene/world_map.c').read_text()
    table=src.split('struct SceneEntrance gWorldSceneEntrances[] = {',1)[1].split('};',1)[0]
    return {name:(int(x),int(z)) for name,x,z in re.findall(
        r'\{(WORLD_MAP_FROM_\w+),\s*CONDITION_ALWAYS,\s*(\d+),\s*0,\s*(\d+),',table)}

def land_route(component, start, end):
    """Four-neighbour path on the 4px lattice, no coordinate wrap."""
    sx,sz=(v//4 for v in start); ex,ez=(v//4 for v in end)
    cid=component[sz,sx]
    if not cid or component[ez,ex]!=cid: return None
    q=deque([(sx,sz)]); parent={(sx,sz):None}; target=(ex,ez)
    h,w=component.shape
    while q:
        x,z=q.popleft()
        if (x,z)==target:
            path=[]; p=target
            while p is not None:
                path.append([p[0]*4,p[1]*4]); p=parent[p]
            return path[::-1]
        for a,b in ((x+1,z),(x-1,z),(x,z+1),(x,z-1)):
            if 0<=a<w and 0<=b<h and (a,b) not in parent and component[b,a]==cid:
                parent[a,b]=(x,z); q.append((a,b))
    raise AssertionError('component connectivity disagrees with BFS')

def audit(t, root=ROOT):
    m=raster(t); strict=(m>=1)&(m<=4)
    land,_=label(minimum_filter((m>=5)&(m<=12),size=3,mode='constant',cval=0))
    sea,_=label(minimum_filter(strict|(m==6),size=5,mode='constant',cval=0))
    counts=np.bincount(sea.ravel()); counts[0]=0; ocean=int(counts.argmax())
    es=entrances(root); rows=[]
    for key,(name,(wx,wz),(dx,dz)) in PORTS.items():
        start=es[name]; end=(wx+24*dx,wz+24*dz); egress=(wx+32*dx,wz+32*dz)
        route=land_route(land,start,end)
        rows.append(dict(id=key,entrance=name,entrance_position=start,water=[wx,wz],land=end,egress=egress,
            water_to_land_direction=[dx,dz],strict_water_center=bool(strict[wz//4,wx//4]),
            dry_land_center=bool(m[end[1]//4,end[0]//4]!=6 and land[end[1]//4,end[0]//4]),
            main_ocean=bool(sea[wz//4,wx//4]==ocean),dock_clearance=t.dock(wx,wz,dx,dz),
            route_length_pixels=None if route is None else 4*(len(route)-1),route=route))
    return dict(ocean_component=ocean,ports=rows,
        limitations=['default terrain only, 4px quantized path; real entrance can be off lattice',
        'path ignores dynamic actors, exit/step triggers, story swaps and encounters',
        'a connected main ocean does not establish a bounded safe route to the proposed islands',
        'no acquisition or departure approved'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    r=audit(Terrain());a.out.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps([{k:v for k,v in row.items() if k!='route'} for row in r['ports']],indent=2))
