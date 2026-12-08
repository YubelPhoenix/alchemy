#!/usr/bin/env python3
"""Read-only survey of the expanded world. Excludes unverified extension water."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.ndimage import label,minimum_filter,distance_transform_edt
from skimage.graph import MCP
from PIL import Image,ImageDraw,ImageFont
from naval_extended_world import ROOT,build,EXTENT
from naval_extended_overview import extended_raster
from naval_campaign_ports import PORTS,land_route
from naval_eastern_campaign import render,DIRS

NAMES=(('Port Veylan','Caer Vareth','Eldermere','The Hollow Crown','Dunrath Citadel','The Sepulcher of Kings'),('Sareth','Temple of Aion','The Erebian Depths','Sanctum of the First Silence'))
ANCHOR=PORTS['lalivero'][1]

def masks(t,report,cells):
    m=extended_raster(t)
    confirmed=np.repeat(np.repeat(cells,8,axis=0),8,axis=1)
    confirmed[:2048,:2048]=True # original TBS terrain authoritative here
    sea=minimum_filter(confirmed & np.isin(m,[1,2,3,4,6]),size=5,mode='constant',cval=0)
    authored=np.zeros(m.shape,bool)
    for x,z,l,_,new in report['edits']:
        if l==0 and new: authored[z//4:z//4+8,x//4:x//4+8]=True
    land=minimum_filter(authored & np.isin(m,[5,7,8,9,10,11,12]),size=3,mode='constant',cval=0)
    return m,sea,land

def route_grid(sea,start=ANCHOR):
    # 5px nodes share the exact 1.25px movement lattice. Edges = four frames.
    xs=np.arange(start[0]%5,EXTENT,5);zs=np.arange(start[1]%5,EXTENT,5)
    grid=sea[np.ix_(zs//4,xs//4)].copy()
    for d in (-5,-3.75,-2.5,-1.25,1.25,2.5,3.75,5):
        xx=np.floor((xs+d)/4).astype(int);zz=np.floor((zs+d)/4).astype(int)
        grid &= sea[np.ix_(zs//4,np.clip(xx,0,3071))]
        grid &= sea[np.ix_(np.clip(zz,0,3071),xs//4)]
    grid[:,(xs<5)|(xs>=EXTENT-5)]=False;grid[(zs<5)|(zs>=EXTENT-5),:]=False
    start_idx=((start[1]-zs[0])//5,(start[0]-xs[0])//5)
    # Dock anchor may be too close to shore to satisfy all four directions.
    # Any adjacent retained node already verifies the full edge to the anchor.
    if sea[start[1]//4,start[0]//4]:grid[start_idx]=True
    return xs,zs,grid,start_idx

def check_route(sea,points):
    legs=[];frames=0
    for a,b in zip(points,points[1:]):
        dx,dz=b[0]-a[0],b[1]-a[1]
        assert abs(dx)+abs(dz)==5,(a,b)
        key={(5,0):'RIGHT',(-5,0):'LEFT',(0,5):'DOWN',(0,-5):'UP'}[(dx,dz)]
        for k in range(5):
            x4,z4=4*a[0]+k*dx,4*a[1]+k*dz
            assert 0<=x4<EXTENT*4 and 0<=z4<EXTENT*4 and sea[z4//16,x4//16],(x4,z4)
        if legs and legs[-1]['key']==key:legs[-1]['frames']+=4;legs[-1]['end']=b
        else:legs.append(dict(key=key,frames=4,end=b))
        frames+=4
    return dict(frames=frames,legs=legs,points=points)

def audit(root=ROOT):
    t,_,_,report,cells=build(root);m,sea,land=masks(t,report,cells)
    xs,zs,grid,anchor=route_grid(sea);comp,_=label(grid);cid=int(comp[anchor]);assert cid,'anchor fails conservative five-pixel node policy'
    coarse,_=label(sea);coarse_id=coarse[ANCHOR[1]//4,ANCHOR[0]//4]
    regions=[];goals=[]
    for r,names in zip(report['regions'],NAMES):
        x0,z0,x1,z1=r['envelope'];sl=np.s_[z0//4:z1//4,x0//4:x1//4]
        ll=land[sl];c,_=label(ll);counts=np.bincount(c.ravel());counts[0]=0;ll=c==counts.argmax();clear=distance_transform_edt(ll)*4
        def dry(x,z):return x0<=x<x1 and z0<=z<z1 and ll[(z-z0)//4,(x-x0)//4]
        candidates=[];local=[]
        for z in range(z0+(ANCHOR[1]-z0)%20,z1,20):
            for x in range(x0+(ANCHOR[0]-x0)%20,x1,20):
                iy,ix=(z-zs[0])//5,(x-xs[0])//5
                if not grid[iy,ix] or m[z//4,x//4] not in (1,2,3,4):continue
                for dx,dz in DIRS:
                    if not all(dry(x+k*dx,z+k*dz) for k in range(24,49,4)):continue
                    if not all(m[(z+k*dz)//4,(x+k*dx)//4] in range(1,13) for k in range(0,25,4)):continue
                    row=(x,z,dx,dz,iy,ix);local.append(row)
                    if comp[iy,ix]==cid:candidates.append(row)
        pool=candidates or local;assert pool,r['name']
        x,z,dx,dz,iy,ix=min(pool,key=lambda p:(abs(p[0]-ANCHOR[0])+abs(p[1]-ANCHOR[1]),p))
        egress=[x+32*dx,z+32*dz];chosen=[];sites=[];paths=[]
        yy,xx=np.indices(clear.shape);xx=xx*4+x0;yy=yy*4+z0
        mountain=distance_transform_edt(~np.isin(m[sl],[14,15]))*4
        for i,name in enumerate(names):
            valid=clear>=24
            if i==0:score=-np.hypot(xx-egress[0],yy-egress[1])+.25*np.minimum(clear,80)
            else:
                sep=np.minimum.reduce([np.hypot(xx-a,yy-b) for a,b in chosen]);valid&=sep>=112;score=sep+np.minimum(clear,80)*.8
                if name=='Caer Vareth':valid&=clear>=48;score=2*np.minimum(clear,96)+.25*sep
                if name in ('Dunrath Citadel','The Erebian Depths'):valid&=mountain<=96;score=sep+np.minimum(clear,80)*.8-mountain
            assert valid.any(),name
            b,a=np.unravel_index(np.where(valid,score,-np.inf).argmax(),score.shape);pos=[int(xx[b,a]),int(yy[b,a])];chosen.append(pos)
            path=land_route(ll.astype(np.uint8),[egress[0]-x0,egress[1]-z0],[pos[0]-x0,pos[1]-z0]);assert path
            paths.append([[a+x0,b+z0] for a,b in path]);sites.append(dict(role=name,position=pos,clearance_px=float(clear[b,a]),walk_length_px=4*(len(path)-1)))
        goals.append((iy,ix) if candidates else None)
        regions.append(dict(name=r['name'],envelope=r['envelope'],dock_candidates=len(local),reachable_dock_candidates=len(candidates),four_pixel_connected_dock_candidates=int(sum(coarse[z//4,x//4]==coarse_id for x,z,*_ in local)),water=[x,z],land=[x+24*dx,z+24*dz],egress=egress,direction=[dx,dz],sites=sites,walk_paths=paths,route=None))
    reachable=[g for g in goals if g is not None]
    if reachable:
        solver=MCP(np.where(grid,1.,np.inf),fully_connected=False);solver.find_costs([anchor],reachable)
        for region,goal in zip(regions,goals):
            if goal is None:continue
            points=[[int(xs[x]),int(zs[z])] for z,x in solver.traceback(goal)]
            assert points[0]==list(ANCHOR) and points[-1]==region['water']
            region['route']=check_route(sea,points)
    return t,dict(terrain_sha256=report['candidate_sha256'],mainland_diagnostic_water=list(ANCHOR),regions=regions,limitations=['Conservative subset of exact cardinal sailing lattice, not exhaustive and not a native voyage','Original world uses original collision; extension excludes unconfirmed registered water','Dock/land paths diagnostic only; no scenes, story gates, or ownership'])

def route_chart(report,out):
    t,_,_,geometry,cells=build();m,sea,land=masks(t,geometry,cells)
    comp,_=label(sea);cid=comp[ANCHOR[1]//4,ANCHOR[0]//4]
    rgb=np.full((*m.shape,3),(55,62,70),dtype=np.uint8)
    rgb[sea]=(72,111,135);rgb[comp==cid]=(32,87,134)
    rgb[np.isin(m,[5,7,8,9,10,11,12,13,14,15])]=(112,136,90)
    rgb[land]=(100,195,155)
    im=Image.new('RGB',(960,1050),'#14202b');im.paste(Image.fromarray(rgb).resize((900,900),Image.Resampling.NEAREST),(30,70));d=ImageDraw.Draw(im)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    d.text((30,18),'ASHFALL | Proposed maritime routes',font=bold,fill='white')
    def xy(p):return (30+p[0]*900/EXTENT,70+p[1]*900/EXTENT)
    d.rectangle((30,70,630,670),outline='#a7b3bd',width=1)
    for region in report['regions']:
        if region['route']:d.line([xy(p) for p in region['route']['points']],fill='#ffd379',width=4)
        x,z=xy(region['water']);d.ellipse((x-5,z-5,x+5,z+5),fill='#ffd379' if region['route'] else '#e58884',outline='white')
        d.text((x+10,z-16),region['name'],font=font,fill='white',stroke_width=2,stroke_fill='#14202b')
    x,z=xy(ANCHOR);d.ellipse((x-5,z-5,x+5,z+5),fill='#ffd379',outline='white');d.text((x-12,z-20),'Lalivero candidate',anchor='ra',font=font,fill='white',stroke_width=2,stroke_fill='#14202b')
    d.text((30,985),'Gold: exact static route   Dark blue: connected water   Pale blue: other components',font=font,fill='#dce6ee')
    d.text((30,1010),'Grey: excluded or insufficient clearance. No approved natural voyage.',font=font,fill='#dce6ee');im.save(out)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    t,r=audit();(a.out/'survey.json').write_text(json.dumps(r,indent=2)+'\n');render(t,r,a.out/'campaign-sites.png');route_chart(r,a.out/'maritime-routes.png')
    for region in r['regions']:print({k:v for k,v in region.items() if k not in ('walk_paths','route')},'sailing frames',region['route']['frames'] if region['route'] else None)
if __name__=='__main__':main()
