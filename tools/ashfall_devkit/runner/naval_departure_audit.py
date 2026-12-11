#!/usr/bin/env python3
"""Conservative static departure audit: default terrain, not natural play."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.ndimage import label,minimum_filter
from naval_terrain import Terrain
from naval_landmass import raster


def audit(t):
    m=raster(t)
    lands,_=label(minimum_filter((m>=5)&(m<=12),size=3,mode='constant',cval=0))
    seas,_=label(minimum_filter(((m>=1)&(m<=4))|(m==6),size=5,mode='constant',cval=0))
    sizes=np.bincount(lands.ravel());sc=np.bincount(seas.ravel());sc[0]=0
    ocean=int(sc.argmax());kalay=int(lands[2168//4,5592//4]); candidates=[]
    # Screen land-connected alternatives close to Kalay; east, west, north, south.
    for z in range(1600,3200,8):
        for x in range(4600,6400,8):
            if seas[z//4,x//4]!=ocean:continue
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                lx,lz=x+24*dx,z+24*dz
                if lands[lz//4,lx//4]!=kalay:continue
                if t.dock(x,z,dx,dz):candidates.append((x,z,lx,lz))
    candidates.sort(key=lambda c:(c[2]-5592)**2+(c[3]-2168)**2)
    chosen=[]
    for x,z,lx,lz in candidates:
        if all((x-a['water'][0])**2+(z-a['water'][1])**2>=128**2 for a in chosen):
            chosen.append(dict(water=[x,z],land=[lx,lz],land_component=kalay))
        if len(chosen)==6:break
    old=[]
    for x,z in [(5792,2568),(4632,2008),(6000,2784),(4488,2240)]:
        i=int(lands[z//4,x//4]);old.append(dict(land=[x,z],component=i,component_samples=int(sizes[i]),shares_kalay=i==kalay))
    return dict(kalay_component=kalay,kalay_samples=int(sizes[kalay]),ocean_component=ocean,previous_departures=old,candidate_count=len(candidates),alternatives=chosen,caveats=['static default map, conservative 4px lattice connectivity; does not verify native routes, trigger gates, visual quality or campaign availability','different coordinate orientations require generalized boarding; only east-facing test currently implemented'])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();d=audit(Terrain());a.out.write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
