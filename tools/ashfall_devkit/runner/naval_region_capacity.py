#!/usr/bin/env python3
"""Conservative original region capacity from default world collision.
No terrain edits. Square footprint and 64px water buffer must be entirely
strict water, within the world, within the main connected ocean, and 384px
away from the candidate departure. This is not a graphics or story audit.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import label, minimum_filter
from PIL import Image, ImageDraw, ImageFont
from naval_terrain import Terrain
from naval_landmass import raster

ANCHOR=(5816,2568)
SIZES=(192,256,384,512,768,1024)
BUFFER=64

def candidates(data):
    strict=(data>=1)&(data<=4)
    navigable=strict|(data==6)
    labels,_=label(minimum_filter(navigable,size=5,mode='constant',cval=0))
    ocean=labels[ANCHOR[1]//4,ANCHOR[0]//4]
    if not ocean: raise ValueError('departure is not clear water')
    # Integral image includes an extra zero row and column; inclusive bounds.
    integral=np.pad((~strict).astype(np.int32),((1,0),(1,0))).cumsum(0).cumsum(1)
    options=[]
    for size in SIZES:
        extent=size//2+BUFFER; r=extent//4
        xs=np.arange(0,8192,32); zs=np.arange(0,8192,32)
        X,Z=np.meshgrid(xs,zs); mask=(X>=extent)&(Z>=extent)&(X<8192-extent)&(Z<8192-extent)
        dist=(X-ANCHOR[0])**2+(Z-ANCHOR[1])**2
        mask&=(dist>=(extent+384)**2)&(dist<=1800**2)
        x=X[mask]//4; z=Z[mask]//4
        total=integral[z+r+1,x+r+1]-integral[z-r,x+r+1]-integral[z+r+1,x-r]+integral[z-r,x-r]
        ok=(total==0)&(labels[z,x]==ocean)
        x=x[ok]*4; z=z[ok]*4
        order=np.argsort((x-ANCHOR[0])**2+(z-ANCHOR[1])**2,kind='stable')
        sites=[]
        for i in order:
            a,b=int(x[i]),int(z[i]); q0=(a-size//2)//512; q1=(a+size//2-1)//512; r0=(b-size//2)//512; r1=(b+size//2-1)//512
            if any(max(abs(a-s['x']),abs(b-s['z']))<size+2*BUFFER for s in sites):continue
            sites.append(dict(x=a,z=b,footprint=size,buffer=BUFFER,quarters=[j*16+k for j in range(r0,r1+1) for k in range(q0,q1+1)]))
            if len(sites)==3:break
        options.append(dict(footprint=size,grid_centers=int(ok.sum()),options=sites))
    return options

def render(data,options,out):
    sea=(data>=1)&(data<=4); colors=np.where(sea[:,:,None],np.array([33,85,119],dtype=np.uint8),np.array([108,140,96],dtype=np.uint8)); image=Image.fromarray(colors).resize((1024,1024),Image.Resampling.NEAREST)
    canvas=Image.new('RGB',(1088,1168),(245,246,247)); canvas.paste(image,(32,54)); d=ImageDraw.Draw(canvas)
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14); b=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
    d.text((32,14),'ASHFALL | Alternative landmass scales',fill='#18212c',font=b)
    colors=['#ffdb85','#ffb278','#f38c9a','#9ce6ce','#d7bbff','#ffffff']
    for row,c in zip(options,colors):
        if not row['options']: continue
        s=row['options'][0]; x=32+s['x']/8; z=54+s['z']/8; r=s['footprint']/16
        d.rectangle((x-r,z-r,x+r,z+r),outline=c,width=2)
    x,z=32+ANCHOR[0]/8,54+ANCHOR[1]/8;d.ellipse((x-4,z-4,x+4,z+4),fill='#ff775f');d.text((x+7,z-12),'D1',font=f,fill='white',stroke_width=1,stroke_fill='#18212c')
    for i,(row,c) in enumerate(zip(options,colors)):
        x=32+i*170
        d.rectangle((x,1093,x+18,1105),fill='#205577',outline=c,width=2)
        d.text((x+25,1090),str(row['footprint'])+' px'+(' (none)' if not row['options'] else ''),font=f,fill='#18212c')
    d.text((32,1120),'Alternative footprints, not simultaneous placements. Every option has 64px strict-water buffer.',fill='#18212c',font=f)
    d.text((32,1140),'Source collision survey only; geography, visuals, plot, and access are unapproved.',fill='#18212c',font=f);canvas.save(out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    data=raster(Terrain()); options=candidates(data)
    for row in options:
        for s in row['options']:
            x,z=s['x']//4,s['z']//4;r=(s['footprint']//2+BUFFER)//4
            assert ((data[z-r:z+r+1,x-r:x+r+1]>=1)&(data[z-r:z+r+1,x-r:x+r+1]<=4)).all()
    (a.out/'region-capacity.json').write_text(json.dumps(options,indent=2)+'\n');render(data,options,a.out/'region-capacity.png');print([(r['footprint'],r['grid_centers']) for r in options])
