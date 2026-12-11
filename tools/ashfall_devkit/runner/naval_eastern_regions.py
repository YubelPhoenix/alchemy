#!/usr/bin/env python3
"""Full-grid eastern prototype survey. No production edits; manifest is reversible."""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve
from scipy.ndimage import maximum_filter, distance_transform_edt, label
from PIL import Image,ImageDraw,ImageFont
from naval_continents import Terrain, ROOT, TABLE, shape, generate, apply_edits, graphics, validate
from naval_landmass import raster
from tla_geography_audit import tla_decode,LAND

SIZES=((1536,1536),(1280,1536),(1024,1536),(1024,1280),(1024,1024),(768,1280),(768,1024))

def joint_water(root=ROOT):
    t=Terrain(root); b=raster(t); v,k,*_=tla_decode(root); a=v[1024:3072,1024:3072]; known=np.repeat(np.repeat(k[128:384,128:384],8,0),8,1)
    joint=np.isin(b,[1,2,3,4]) & known & np.isin(a,[1,2,3,4]); cells=joint.reshape(256,8,256,8).all((1,3))
    return t,b,a,known,joint,cells,v,k

def footprint(w,h,i):
    x=(np.arange(0,w,4)+2-w/2)/(w/2);z=(np.arange(0,h,4)+2-h/2)/(h/2);xx,zz=np.meshgrid(x,z)
    land=shape(i,xx,zz)[0]>0
    return land.reshape(h//32,8,w//32,8).any((1,3))

def options(cells,w,h,i):
    m=maximum_filter(np.pad(footprint(w,h,i),2),size=5)
    bad=np.rint(fftconvolve((~cells).astype(float),m[::-1,::-1].astype(float),mode='valid'))
    ys,xs=np.where((bad==0)&(np.arange(bad.shape[1])[None,:]*32+w//2+64>=6144))
    sites=[];clear=distance_transform_edt(np.pad(cells,1))[1:-1,1:-1]
    for x,z in zip(xs,ys):
        assert cells[z:z+m.shape[0],x:x+m.shape[1]][m].all()
        core=footprint(w,h,i); q=clear[z+2:z+2+h//32,x+2:x+2+w//32][core]
        sites.append((int(x*32+64),int(z*32+64),float(q.min())))
    return sorted(sites,key=lambda s:(-s[2],s[1],s[0]))

def payload(t):return ('\n'.join('\t'.join(row) for row in t.blocks)+'\n').encode()

def survey(root=ROOT):
    t,b,a,k,joint,cells,v,full_known=joint_water(root);counts=[];chosen=[]
    for w,h in SIZES:
        for i in (0,1):
            sites=options(cells,w,h,i);counts.append(dict(width=w,height=h,shape=i,count=len(sites),best=sites[0] if sites else None))
    # Northern elongated land and southern broader region. Keep separate padded envelopes.
    for name,w,h,i in [('Eastern Reach North',768,1280,0),('Eastern Reach South',1024,1024,1)]:
        sites=options(cells,w,h,i)
        for x,z,clear in sites:
            if any(not (x+w+128<=r[1][0] or x>=r[1][2]+128 or z+h+128<=r[1][1] or z>=r[1][3]+128) for r in chosen):continue
            chosen.append((name,(x,z,x+w,z+h)));break
        else:raise ValueError('no separated placement')
    base_sha=hashlib.sha256((root/TABLE).read_bytes()).hexdigest();assert hashlib.sha256(payload(t)).hexdigest()==base_sha
    edits,regions=generate(t,chosen,require_rectangle=False); apply_edits(t,edits); m=raster(t);delta=m!=b
    # Every edited cell (including visual-only edits) must be joint strict water with a 64px square halo.
    buffered=maximum_filter((~cells).astype(np.uint8),size=5,mode='constant',cval=1)==0
    for x,z,l,old,new in edits:assert buffered[z//32,x//32],(x,z,l)
    assert joint[delta].all()
    report=validate(t,b,edits,regions)
    for r in report['regions']:
        x0,z0,x1,z1=r['envelope'];sl=np.s_[z0//4:z1//4,x0//4:x1//4]
        # Original land in envelope is not part of the prototype.
        new_land=np.isin(m[sl],LAND)&~np.isin(b[sl],LAND)
        r['authored_land_samples']=int(new_land.sum());r['original_land_samples_in_envelope']=int(np.isin(b[sl],LAND).sum())
        walk=(m[sl]>=5)&(m[sl]<=12)&new_land;lab,_=label(walk);cnt=np.bincount(lab.ravel());cnt[0]=0;big=int(cnt.argmax());assert cnt[big]/walk.sum()>.94
        clear=distance_transform_edt(lab==big);zz,xx=np.unravel_index(clear.argmax(),clear.shape);r.update(authored_walkable_samples=int(walk.sum()),authored_largest_component=int(cnt[big]),walking_fixture=[int(x0+xx*4+2),int(z0+zz*4+2)])
    report.update(base_sha256=base_sha,candidate_sha256=hashlib.sha256(payload(t)).hexdigest(),edits=edits,shape_options=counts,full_tbs_extent=[8192,8192],full_tla_extent=[16384,16384],registration_offset=[4096,4096],strict_joint_water_samples=int(joint.sum()),eastern_scope_center_x_min=6144,buffer_each_side=64,all_edited_cells_protected=True,warning='Experimental placement only. Default attributes, no story substitutions; not natural access or approved geography. TLA beyond the registered TBS grid is outside the present TBS coordinate space.')
    return report,t,b,a,k,m

def render(report,t,b,a,k,m,out):
    land=np.isin(b,LAND);tl=np.isin(a,LAND)&k;new=np.isin(m,LAND)&~land
    p=np.full((*b.shape,3),(30,70,100),np.uint8);p[~k]=[55,58,65];p[tl&~land]=[185,153,85];p[land]=[112,160,110];p[new]=[90,210,210]
    im=Image.new('RGB',(1088,1150),(245,246,247));im.paste(Image.fromarray(p).resize((1024,1024),Image.Resampling.NEAREST),(32,64));d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);bf=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',23)
    d.text((32,17),'ASHFALL | Full engine grid — Eastern Reach prototypes',font=bf,fill='#18212c');d.line((800,64,800,1088),fill='#b5e3ee',width=1)
    for r in report['regions']:
        x,z,X,Z=r['envelope'];d.rectangle((32+x/8,64+z/8,32+X/8,64+Z/8),outline='#ffffff',width=2);d.text((32+x/8-8,64+z/8-22),r['name'],font=f,fill='white',stroke_width=2,stroke_fill='#18212c')
        graphics(t,r['envelope']).save(out/(r['name'].lower().replace(' ','-')+'.png'))
    for i,(c,s) in enumerate([('#70a06e','TBS land'),('#b99955','TLA land'),('#5ad2d2','New terrain'),('#373a41','Unconfirmed TLA')]):
        x=32+i*260;d.rectangle((x,1106,x+18,1124),fill=c);d.text((x+25,1105),s,font=f,fill='#18212c')
    im.save(out/'eastern-grid.png')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);r,t,b,tl,k,m=survey();(a.out/'eastern-regions.json').write_text(json.dumps(r,indent=2)+'\n');render(r,t,b,tl,k,m,a.out);print(json.dumps({k:v for k,v in r.items() if k!='edits'},indent=2))
if __name__=='__main__':main()
