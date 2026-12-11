#!/usr/bin/env python3
"""Static proposed campaign sites on reversible Pass418 terrain. No ROM edits."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import label,minimum_filter,distance_transform_edt
from PIL import Image,ImageDraw,ImageFont
from naval_continents import Terrain,apply_edits,graphics,ROOT,TABLE
from naval_landmass import raster
from naval_campaign_ports import PORTS,land_route

MANIFEST=Path(__file__).parent/'data/pass418_eastern_regions.json'
ROLES=(('Harbor settlement','Capital','Outlying settlement','Royal palace','Mountain fortress','Prison archive'),('Harbor settlement','Ancient temple','Subterranean labyrinth','Sealed sanctuary'))
DIRS=((1,0),(-1,0),(0,1),(0,-1))

def audit(root=ROOT):
    manifest=json.loads(MANIFEST.read_text());t=Terrain(root);base=raster(t)
    assert hashlib.sha256((root/TABLE).read_bytes()).hexdigest()==manifest['base_sha256']
    apply_edits(t,manifest['edits']);m=raster(t)
    sea,_=label(minimum_filter(np.isin(m,[1,2,3,4,6]),size=5,mode='constant',cval=0))
    _,main,_=PORTS['lalivero'];cid=sea[main[1]//4,main[0]//4];assert cid
    result=[]
    for r,roles in zip(manifest['regions'],ROLES):
        x0,z0,x1,z1=r['envelope'];sl=np.s_[z0//4:z1//4,x0//4:x1//4]
        # Exclude original land in the north envelope.
        land=minimum_filter(np.isin(m[sl],range(5,13))&np.isin(base[sl],[1,2,3,4]),size=3,mode='constant',cval=0)
        comps,_=label(land);counts=np.bincount(comps.ravel());counts[0]=0;land=comps==counts.argmax()
        def safe(x,z):return x0<=x<x1 and z0<=z<z1 and land[(z-z0)//4,(x-x0)//4]
        docks=[]
        zz,xx=np.where((sea[sl]==cid)&np.isin(m[sl],[1,2,3,4]))
        for a,b in zip(xx,zz):
            x,z=int(a*4+x0),int(b*4+z0)
            for dx,dz in DIRS:
                if safe(x+24*dx,z+24*dz) and safe(x+32*dx,z+32*dz) and t.dock(x,z,dx,dz):docks.append((x,z,dx,dz))
        assert docks,r['name']
        x,z,dx,dz=min(docks,key=lambda p:(abs(p[0]-main[0])+abs(p[1]-main[1]),p))
        egress=[x+32*dx,z+32*dz];clear=distance_transform_edt(land)*4
        yy,xx=np.indices(clear.shape);xx=xx*4+x0;yy=yy*4+z0
        chosen=[];sites=[];paths=[];mountain_distance=distance_transform_edt(~np.isin(m[sl],[14,15]))*4
        for i,role in enumerate(roles):
            valid=clear>=24
            if i==0:score=-np.hypot(xx-egress[0],yy-egress[1])+0.25*np.minimum(clear,80)
            else:
                sep=np.minimum.reduce([np.hypot(xx-a,yy-b) for a,b in chosen]);valid&=sep>=112;score=sep+np.minimum(clear,80)*.8
                if role=='Capital':valid&=clear>=48;score=2*np.minimum(clear,96)+.25*sep
                if role in ('Mountain fortress','Subterranean labyrinth'):valid&=mountain_distance<=96;score=sep+np.minimum(clear,80)*.8-mountain_distance
            assert valid.any(),role
            b,a=np.unravel_index(np.where(valid,score,-np.inf).argmax(),score.shape)
            pos=[int(xx[b,a]),int(yy[b,a])];chosen.append(pos)
            local=lambda p:[p[0]-x0,p[1]-z0]
            path=land_route(land.astype(np.uint8),local(egress),local(pos));assert path
            paths.append([[a+x0,b+z0] for a,b in path]);sites.append(dict(role=role,position=pos,clearance_px=float(clear[b,a]),walk_length_px=4*(len(path)-1)))
        result.append(dict(name=r['name'],envelope=r['envelope'],dock_candidates=len(docks),water=[x,z],land=[x+24*dx,z+24*dz],egress=egress,direction=[dx,dz],same_ocean_component_as_lalivero=True,sites=sites,walk_paths=paths))
    return t,dict(terrain_sha256=manifest['candidate_sha256'],mainland_diagnostic_water=list(main),regions=result,limitations=['4px default collision lattice, not actual 1.25px native input route','No acquisition, world triggers, actors, scene entrances or story gates implemented','Lalivero is not a natural verified port; Babi shipwreck and ending unchanged','Names and roles provisional; protected canon unchanged'])

def render(t,r,out):
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14);bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
    im=Image.new('RGB',(1260,810),'#14202b');d=ImageDraw.Draw(im);d.text((24,16),'ASHFALL | Eastern campaign — proposed ports and destinations',font=bold,fill='white')
    for i,region in enumerate(r['regions']):
        x0,z0,x1,z1=region['envelope'];g=graphics(t,region['envelope']);g.thumbnail((570,650));ox=25+i*630;oy=82;im.paste(g,(ox,oy));d.text((ox,52),region['name'],font=bold,fill='white')
        def xy(p):return ox+(p[0]-x0)*g.width/(x1-x0),oy+(p[1]-z0)*g.height/(z1-z0)
        for path in region['walk_paths']:d.line([xy(p) for p in path],fill='#f2cf74',width=1)
        for n,s in enumerate(region['sites'],1):
            x,z=xy(s['position']);d.ellipse((x-9,z-9,x+9,z+9),fill='#162c3c',outline='white',width=2);d.text((x,z),str(n),anchor='mm',font=font,fill='white');d.text((ox+(n-1)%2*290,735+(n-1)//2*20),f'{n}  {s["role"]}',font=font,fill='white')
        x,z=xy(region['water']);d.rectangle((x-5,z-5,x+5,z+5),fill='#44d5fc',outline='white');d.text((x-6,z-18),'Dock',font=font,fill='white',stroke_width=2,stroke_fill='#14202b')
    d.text((24,792),'Native tile preview + static path overlay; proposed sites only, not in-game towns.',font=font,fill='#c1d0dd');im.save(out)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);t,r=audit();(a.out/'survey.json').write_text(json.dumps(r,indent=2)+'\n');render(t,r,a.out/'campaign-sites.png');print(json.dumps([{k:v for k,v in x.items() if k!='walk_paths'} for x in r['regions']],indent=2))
