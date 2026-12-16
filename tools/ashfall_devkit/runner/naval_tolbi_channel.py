#!/usr/bin/env python3
"""Plan a non-wrapping Tolbi route on the exact cardinal Q16 movement lattice.
Static default terrain only; controller execution is a separate native test.
"""
import argparse, heapq, json
from pathlib import Path
import numpy as np
from scipy.ndimage import minimum_filter, label
from naval_landmass import raster
from naval_terrain import Terrain

START=(4632,1984)
BOUNDS=(3132,734,5240,3234)

def plan(t):
    m=raster(t)
    clear=minimum_filter(((m>=1)&(m<=4))|(m==6),size=5,mode='constant',cval=0)
    wide=minimum_filter(clear,size=65,mode='constant',cval=0)
    # Multiply coordinates by four: cardinal movement is exactly 5/4 pixels.
    xs=START[0]*4+5*np.arange(-1200,801); zs=START[1]*4+5*np.arange(-1000,1001)
    grid=clear[np.ix_(zs//16,xs//16)]
    grid &= (xs[None,:]<=BOUNDS[2]*4)
    start=(1000,1200)
    comp,_=label(grid); cid=comp[start]; assert cid
    goals=np.argwhere((comp==cid)&wide[np.ix_(zs//16,xs//16)])
    if not len(goals): raise ValueError('no reachable wide water')
    goal=tuple(map(int,goals[np.argmin(abs(goals[:,0]-start[0])+abs(goals[:,1]-start[1]))]))
    def h(p):return abs(p[0]-goal[0])+abs(p[1]-goal[1])
    queue=[(h(start),0,start)]; dist={start:0}; prev={start:None}
    while queue:
        _,g,p=heapq.heappop(queue)
        if g!=dist[p]:continue
        if p==goal:break
        for dz,dx in ((0,1),(0,-1),(1,0),(-1,0)):
            q=(p[0]+dz,p[1]+dx)
            if not (0<=q[0]<grid.shape[0] and 0<=q[1]<grid.shape[1] and grid[q]):continue
            if g+1>=dist.get(q,10**9):continue
            dist[q]=g+1;prev[q]=p;heapq.heappush(queue,(g+1+h(q),g+1,q))
    else:raise ValueError('no route')
    path=[]; p=goal
    while p is not None:path.append(p);p=prev[p]
    path.reverse();legs=[]
    for a,b in zip(path,path[1:]):
        key={(0,1):'RIGHT',(0,-1):'LEFT',(1,0):'DOWN',(-1,0):'UP'}[(b[0]-a[0],b[1]-a[1])]
        if legs and legs[-1]['key']==key:legs[-1]['frames']+=1
        else:legs.append(dict(key=key,frames=1))
        legs[-1]['end']=[float(xs[b[1]]/4),float(zs[b[0]]/4)]
    return dict(start=list(START),bounds=list(BOUNDS),goal=legs[-1]['end'],frames=len(path)-1,legs=legs,wide_clearance_radius=128,limitations='static default collision; no natural campaign or runtime assertion')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();d=plan(Terrain());a.out.write_text(json.dumps(d,indent=2)+'\n');print({k:v for k,v in d.items() if k!='legs'},'legs',len(d['legs']))
