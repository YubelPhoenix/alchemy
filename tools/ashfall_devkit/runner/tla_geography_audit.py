#!/usr/bin/env python3
"""Read-only default-tileset geographic comparison; never import TLA geography.
TLA source block offsets are 1024 per layer (32x32 quarters, 512px each).
Missing lower quarters and forbidden byte-2 cells are unknown, not open ocean.
This is a collision-derived survey, not a reconstruction of story-state terrain.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve
from scipy.ndimage import minimum_filter
from PIL import Image, ImageDraw, ImageFont
from naval_terrain import Terrain, ROOT
from naval_landmass import raster
from naval_continents import apply_edits

LAND=(5,7,8,9,10,11,12,14,15)


def tla_decode(root=ROOT):
    p=root/'games/tla/src/map'
    def table(name):
        return np.array([int(x,0) for row in (p/'default'/name).read_text().splitlines()[1:] for x in row.split()],dtype=np.uint8)
    cells=table('cells.tsv').reshape(-1,4)
    packed=table('attributes.tsv').reshape(2,256,4,2)
    tiles=np.stack([packed&15,packed>>4],axis=-1).reshape(2,256,4,4)
    lut=[tiles[l,cells].reshape(-1,2,2,4,4).transpose(0,1,3,2,4).reshape(-1,8,8) for l in range(2)]
    grid=np.array([[int(v,16) if v!='-' else -1 for v in row.split()] for row in (p/'world/blocks.tsv').read_text().splitlines()],dtype=np.int64)
    assert grid.shape==(1024,512)
    blocks=grid.reshape(64,16,32,16).transpose(0,2,1,3).reshape(2,1024,16,16)
    layers=[]
    def arrange(q):return q.reshape(32,32,16,16).transpose(0,2,1,3).reshape(512,512)
    for l in range(2):
        words=blocks[l]; ids=np.where(words>=0,words&65535,0)
        layers.append(lut[l][ids].reshape(32,32,16,16,8,8).transpose(0,2,4,1,3,5).reshape(4096,4096))
    lo,up=layers
    v=np.where(up,up,lo)
    known=arrange((blocks[0]>=0)&(((blocks[0]>>16)&255)!=255))
    return v, known, grid, cells, tiles


def fractions(v):
    h,w=v.shape
    return np.isin(v,LAND).reshape(h//8,8,w//8,8).mean((1,3))


def registration(tb,tl):
    # Match the detailed shared northeastern coastline, not rectangular unfinished
    # land or alternate/special-purpose blocks outside the main TLA geography.
    patch=tb[:85,157:256]; trials=[]
    for scale in (.5,.75,1,1.25,1.5,2):
        s=np.asarray(Image.fromarray(patch.astype('float32')).resize((round(patch.shape[1]*scale),round(patch.shape[0]*scale)),Image.Resampling.BILINEAR))
        h,w=s.shape;n=h*w; ones=np.ones((h,w)); sm=fftconvolve(tl,ones,mode='valid'); sq=fftconvolve(tl**2,ones,mode='valid'); s=s-s.mean()
        corr=fftconvolve(tl,s[::-1,::-1],mode='valid')/np.sqrt(np.maximum(1e-8,(sq-sm**2/n)*(s*s).sum()))
        corr[:64,:]=-1;corr[250:,:]=-1;corr[:,:128]=-1
        y,x=np.unravel_index(corr.argmax(),corr.shape)
        trials.append(dict(scale=scale,score=float(corr[y,x]),offset_cells=[float(x-157*scale),float(y)]))
    return trials


def audit(root=ROOT):
    v,known,grid,cells,tiles=tla_decode(root); t=Terrain(root); b=raster(t); tb=fractions(b); tl=fractions(v);tl[~known]=0
    # Independently check packed nibbles, quarter layout and upper precedence.
    rng=np.random.default_rng(417); matches=0
    for x,z in rng.integers(0,16384,(4096,2)):
        q=z//512*32+x//512; codes=[]
        for l in (0,1):
            i=q+l*1024; row,col=divmod(i,32); word=grid[row*16+z%512//32,col*16+x%512//32];idx=int(word&65535) if word>=0 else 0
            tile=cells[idx,(z%32//16)*2+x%32//16];codes.append(tiles[l,tile,z%16//4,x%16//4])
        assert v[z//4,x//4]==(codes[1] or codes[0]);matches+=1
    trials=registration(tb,tl);best=max(trials,key=lambda r:r['score']); assert best['scale']==1 and best['offset_cells']==[128,128] and best['score']>.9,best
    # Compare corresponding coordinates. Unknown TLA source is never treated as ocean.
    aligned=v[1024:3072,1024:3072]; k=np.repeat(np.repeat(known[128:384,128:384],8,axis=0),8,axis=1)&(aligned!=0)
    tl_land=np.isin(aligned,LAND)&k; tl_water=np.isin(aligned,[1,2,3,4])&k
    tb_land=np.isin(b,LAND);tb_water=np.isin(b,[1,2,3,4])
    manifest=json.loads((root/'tools/ashfall_devkit/runner/data/pass415_continents.json').read_text());apply_edits(t,manifest['edits']);new=np.isin(raster(t),LAND)&~tb_land
    result=[]
    for region in manifest['regions']:
        x0,z0,x1,z1=region['envelope'];s=np.s_[z0//4:z1//4,x0//4:x1//4]; n=new[s]; count=int(n.sum()); r=dict(name=region['name'],new_land_samples=count,overlaps_tla_land=int((n&tl_land[s]).sum()),overlaps_tla_strict_water=int((n&tl_water[s]).sum()),other_or_unknown=int((n&~(tl_land[s]|tl_water[s])).sum()));result.append(r)
    # Require both source games to have strict water over the entire square,
    # plus a 64px surrounding buffer. These are geometric options only.
    joint=tb_water&tl_water
    # 32px cells must be entirely water at all 64 underlying samples.
    joint_cells=joint.reshape(256,8,256,8).all((1,3)); options=[]
    for side in (512,768,1024,1280,1536):
        n=side//32+4
        valid=minimum_filter(joint_cells,size=n,mode='constant',cval=0)
        ys,xs=np.where(valid); centers=[]
        for x,z in sorted(zip(xs,ys),key=lambda p:(p[0]-120)**2+(p[1]-100)**2):
            if all((x-c[0]//32)**2+(z-c[1]//32)**2>=(n+4)**2 for c in centers):
                centers.append([int(x*32),int(z*32)])
            if len(centers)==4:break
        options.append(dict(square_side=side,buffer_each_side=64,candidate_count=int(valid.sum()),separated_centers=centers))
    report=dict(joint_water_options=options,tla_base_quarters_present=int((grid[:512].reshape(32,16,32,16)[:,0,:,0]>=0).sum()),tla_upper_quarters_present=int((grid[512:].reshape(32,16,32,16)[:,0,:,0]>=0).sum()),scalar_checks=matches,registration_trials=trials,best_registration=best,prototypes=result,warning='Default attributes only; local registration is a geographic hypothesis, not proof of story-state identity. Shallow overlap, zero collision and omitted/forbidden blocks are excluded from strict-water claims. No geography changed.')
    return report,(tb_land,tb_water,tl_land,tl_water,k,new)


def render(parts,out):
    tb,water,tl,tw,k,new=parts
    # TBS original land / TLA-only land / proposed land, not in-game art.
    p=np.zeros((*tb.shape,3),np.uint8);p[:]=[35,70,100];p[~k]=[51,54,62];p[tl&~tb]=[187,155,83];p[tb]=[114,162,112];p[tb&tw]=[199,123,110];p[new]=[101,185,206];p[new&tl]=[221,107,167]
    img=Image.fromarray(p).resize((1024,1024),Image.Resampling.NEAREST)
    im=Image.new('RGB',(1088,1170),(243,245,246));im.paste(img,(32,64));d=ImageDraw.Draw(im);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',23)
    d.text((32,16),'ASHFALL | TBS / TLA geographic compatibility',font=bold,fill=(22,36,47));
    items=[((114,162,112),'Existing TBS terrain'),((187,155,83),'TLA land not in TBS'),((199,123,110),'TBS land / TLA water'),((101,185,206),'New prototype'),((221,107,167),'Prototype overlaps TLA land'),((51,54,62),'Unknown / omitted TLA')]
    for i,(c,s) in enumerate(items):
        x=32+(i%3)*340;y=1100+(i//3)*30;d.rectangle((x,y,x+18,y+18),fill=c);d.text((x+25,y),s,font=font,fill=(22,36,47))
    im.save(out)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);r,parts=audit();(a.out/'geography.json').write_text(json.dumps(r,indent=2)+'\n');render(parts,a.out/'geography.png');print(json.dumps(r,indent=2))

if __name__=='__main__':main()
