#!/usr/bin/env python3
"""Read-only full-size and island placement survey; native tiles on disposable terrain."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter, minimum_filter, distance_transform_edt, label
from scipy.signal import fftconvolve
from PIL import Image, ImageDraw, ImageFont
from naval_gaia_boundary import OFFSET, ANCHOR, REGIONS, interior_basin, check_regions
from naval_extended_world import ExtendedTerrain, fields, address, ROOT, TABLE
from naval_extended_overview import extended_raster
from naval_continents import native_candidates, choose, graphics
from tla_geography_audit import tla_decode, LAND
APOJII=(14478-OFFSET,8410-OFFSET)
BUFFER=64

def masks(w,h,r=0,style=1):
    return tuple(np.rot90(a>0,r) for a in fields(w,h,style,False))

def fits(allowed,g):
    h,w=g.shape;core=g.reshape(h//8,8,w//8,8).any((1,3));halo=maximum_filter(np.pad(core,2),size=5)
    if any(a<b for a,b in zip(allowed.shape,halo.shape)):return core,halo,[]
    bad=np.rint(fftconvolve((~allowed).astype(float),halo[::-1,::-1].astype(float),mode='valid'))
    zs,xs=np.where(bad==0)
    return core,halo,[(int(x),int(z)) for x,z in zip(xs,zs) if allowed[z:z+halo.shape[0],x:x+halo.shape[1]][halo].all()]

def survey(out):
    t=ExtendedTerrain(block_rows=656);base=extended_raster(t)
    v,k,*_=tla_decode();known=np.repeat(np.repeat(k,8,0),8,1)
    basin=interior_basin(v,known,tuple(p+OFFSET for p in ANCHOR))[1024:,1024:];v=v[1024:,1024:]
    water=np.isin(v,[1,2,3,4]) & np.isin(base,[1,2,3,4]) & basin
    water[:,(APOJII[0]-BUFFER)//4:]=False
    allowed=water.reshape(384,8,384,8).all((1,3)); initial=allowed.copy()
    full=[]
    for r in range(4):
        g,*_=masks(2304,2560,r);_,_,p=fits(allowed,g);full.append({'rotation_ccw':90*r,'size':[g.shape[1]*4,g.shape[0]*4],'placements':len(p)})
    donor=native_candidates(t); chosen=[]; regions={}; edits=[]
    for w,h,style in [(1024,1280,1),(768,896,0),(640,768,1),(512,640,0)]:
        pool=[]
        for r in range(4):
            g,*_=masks(w,h,r,style);core,halo,ps=fits(allowed,g)
            for x,z in ps:
                cx=(x+2+core.shape[1]/2)*32;cz=(z+2+core.shape[0]/2)*32;target=chosen[0]['center'] if chosen else (8704,2304)
                pool.append(((cx-target[0])**2+(cz-target[1])**2,r,z,x))
        if not pool:continue
        _,r,z,x=min(pool);g,m,f=masks(w,h,r,style);core,halo,ps=fits(allowed,g);assert (x,z) in ps
        allowed[z:z+halo.shape[0],x:x+halo.shape[1]][halo]=False
        x0,z0=(x+2)*32,(z+2)*32;H,W=g.shape;X,Z=x0+W*4,z0+H*4;name=f'Island {len(chosen)+1}'
        inland=distance_transform_edt(g)*4>96;m &= inland;f &= inland&~m
        for iz in range(H//8):
            for ix in range(W//8):
                sl=np.s_[iz*8:(iz+1)*8,ix*8:(ix+1)*8];gg=g[sl];mm=m[sl];ff=f[sl]
                if not gg.any():continue
                if not gg.all():tile=choose(gg,donor['coast'],0x1b,0)
                elif mm.any():tile=choose(mm,donor['mountain'],0x3b,0x1b)
                elif ff.any():tile=choose(ff,donor['forest'],0x1d9,0x1b)
                else:tile=0x1b
                xx,zz=x0+ix*32,z0+iz*32
                for l,new in [(0,tile),(1,0xc80)]:
                    a,b=address(xx,zz,l);old=int(t.blocks[a][b],16)
                    if old!=new:edits.append([xx,zz,l,old,new]);t.blocks[a][b]=format(new,'x')
        regions[name]=(x0,z0,X,Z);chosen.append({'name':name,'envelope':[x0,z0,X,Z],'center':[(x0+X)//2,(z0+Z)//2],'rotation_ccw':90*r,'candidate_positions':len(pool)})
    m=extended_raster(t);checks=check_regions(m,basin,regions);new=np.isin(m,LAND)&~np.isin(base,LAND)
    assert not (maximum_filter(new,size=33)&~water).any();assert all(r['passes_boundary_gate'] and r['passes_buffer_gate'] for r in checks)
    sea=basin&minimum_filter(np.isin(m,[1,2,3,4,6]),size=5,mode='constant',cval=0);labs,_=label(sea);cid=labs[ANCHOR[1]//4,ANCHOR[0]//4];assert cid
    connected=labs==cid;dry,_=label(minimum_filter(np.isin(m,[5,7,8,9,10,11,12]),size=3,mode='constant',cval=0))
    for row,check in zip(chosen,checks):
        x,z,X,Z=row['envelope'];sl=np.s_[z//4:Z//4,x//4:X//4];cc=np.bincount(dry[sl].ravel());cc[0]=0;big=int(cc.argmax());lanes=[]
        zz,xx=np.where(connected[sl]);zz+=z//4;xx+=x//4
        for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
            ok=np.ones(len(xx),bool)
            for i in (6,7,8,9,10):ok &= dry[np.clip(zz+i*dz,0,3071),np.clip(xx+i*dx,0,3071)]==big
            for i in range(7):ok &= np.isin(m[np.clip(zz+i*dz,0,3071),np.clip(xx+i*dx,0,3071)],range(1,13))
            for a,b in zip(xx[ok],zz[ok]):lanes.append([int(a*4),int(b*4),dx,dz,int(m[b+6*dz,a+6*dx])])
        row.update(check=check,walkable_samples=int(cc.sum()),largest_walk_component=int(cc[big]),potential_landing_lanes=len(lanes),sand_lanes=sum(p[-1]==5 for p in lanes),sample_lanes=lanes[:8]);graphics(t,row['envelope']).save(out/(row['name'].lower().replace(' ','-')+'.png'))
    report={'source_sha256':hashlib.sha256((ROOT/TABLE).read_bytes()).hexdigest(),'apojii_native_entry':[14478,8410],'apojii_registered_entry':list(APOJII),'buffer_px':BUFFER,'full_continent_rotations':full,'eligible_32px_cells':int(initial.sum()),'candidate_archipelago':chosen,'total_new_land_samples':int(new.sum()),'original_namaris_land_samples':189647,'draft_edits':edits,'runtime_changed':False,'warning':'Default registered terrain only; no story-state or native gameplay acceptance. Island geometry unapproved. Apojii entrance meridian is a conservative proxy, not full coastline. Original Namaris preserved.'}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    rgb=np.full((*m.shape,3),(44,48,57),np.uint8);rgb[basin]=(37,83,120);rgb[water]=(49,120,150);rgb[np.isin(v,LAND)]=(142,163,116);rgb[np.isin(base,LAND)&~np.isin(v,LAND)]=(89,190,160)
    x,z,X,Z=REGIONS['Namaris'];sl=np.s_[z//4:Z//4,x//4:X//4];rgb[sl][np.isin(base[sl],LAND)]=(209,89,87);rgb[new]=(246,194,100)
    im=Image.new('RGB',(1120,1200),'#19232c');im.paste(Image.fromarray(rgb).resize((1024,1024),Image.Resampling.NEAREST),(48,68));d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);bf=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    xy=lambda x,z:(48+x/12,68+z/12)
    d.text((48,20),'ASHFALL | Namaris relocation survey',font=bf,fill='white');a,b=xy(*APOJII);d.line((a,68,a,1092),fill='#e8a4ab',width=2);d.ellipse((a-5,b-5,a+5,b+5),fill='#e8a4ab');d.text((a-8,b+8),'Apojii',font=f,fill='white',anchor='ra',stroke_width=2,stroke_fill='#19232c')
    for r in chosen:
        x,z,X,Z=r['envelope'];d.rectangle((*xy(x,z),*xy(X,Z)),outline='#f6c264',width=2);d.text(xy(x,z-120),r['name'],font=f,fill='white',stroke_width=2,stroke_fill='#19232c')
    d.text(xy(7650,3250),'Varethia',font=f,fill='white',stroke_width=2,stroke_fill='#19232c');d.text(xy(9600,9380),'Rejected Namaris',font=f,fill='white',stroke_width=2,stroke_fill='#19232c')
    for i,(c,s) in enumerate([((142,163,116),'Registered TLA land'),((89,190,160),'Existing candidate land'),((246,194,100),'Uninstalled island alternatives'),((49,120,150),'Strict eligible water'),((209,89,87),'Rejected exterior land'),((44,48,57),'Excluded / unverified')]):
        a=48+(i%3)*350;b=1110+(i//3)*26;d.rectangle((a,b,a+16,b+16),fill=c);d.text((a+22,b),s,font=f,fill='white')
    d.text((48,1170),'Default collision survey and native-tile drafts — not in-game evidence.',font=f,fill='white');im.save(out/'survey.png')
    print(json.dumps({k:v for k,v in report.items() if k!='draft_edits'},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);survey(a.out)
