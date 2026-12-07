#!/usr/bin/env python3
"""Diagnostic-only 24x24 world bank generator. Retain the original 640 packed IDs.
Outside old grid, unpopulated sectors are synthetic ocean, NOT canonical geography.
No natural access or sailing enabled. Never publish this as a campaign build.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter, distance_transform_edt, label
from scipy.signal import fftconvolve
from PIL import Image,ImageDraw,ImageFont
from naval_continents import Terrain, ROOT, TABLE, shape, choose, native_candidates, lookup, graphics
from naval_landmass import raster
from tla_geography_audit import tla_decode, LAND

EXTENT=12288
# (name, width, height, shape, mirror z, north/south band)
SPECS=(('Varethia',2048,2048,0,True,0),('Namaris',2304,2560,1,False,1))

def block_id(x,z,l):
    if not (0<=x<24 and 0<=z<24):return 1280+l
    if x<16 and z<16:return z*16+x+l*320
    offset=z*8+x-16 if z<16 else 128+(z-16)*24+x
    return 640+l*320+offset

def address(x,z,l):
    q=block_id(x//512,z//512,l)
    return q//32*16+z%512//32,q%32*16+x%512//32

def payload(rows):return ('\n'.join('\t'.join(r) for r in rows)+'\n').encode()

def fields(w,h,i,mirror):
    x=(np.arange(0,w,4)+2-w/2)/(w/2);z=(np.arange(0,h,4)+2-h/2)/(h/2);xx,zz=np.meshgrid(x,z)
    return shape(i,xx,-zz if mirror else zz)

def select(cells,w,h,i,mirror,band):
    land=fields(w,h,i,mirror)[0]>0;core=land.reshape(h//32,8,w//32,8).any((1,3));halo=maximum_filter(np.pad(core,2),size=5)
    zbase=256 if band else 0;sea=cells[zbase:(384 if band else 256),192:384]
    bad=np.rint(fftconvolve((~sea).astype(float),halo[::-1,::-1].astype(float),mode='valid'))
    ys,xs=np.where(bad==0);clear=distance_transform_edt(np.pad(sea,1))[1:-1,1:-1]
    candidates=[]
    for z,x in zip(ys,xs):
        assert sea[z:z+halo.shape[0],x:x+halo.shape[1]][halo].all()
        d=clear[z+2:z+2+h//32,x+2:x+2+w//32][core].min();candidates.append((float(d),int(x+194),int(z+zbase+2)))
    if not candidates:raise ValueError((w,h,i,mirror,band))
    _,x,z=max(candidates,key=lambda s:(s[0],-s[2],-s[1]));return x*32,z*32,len(candidates)

def extend_blocks(t):
    if len(t.blocks)!=320:raise ValueError("expected base table, not extended world")
    # append 640 ext sectors + 2 sentinels (last row padded to 32 blocks)
    for qrow in range(20,41):
        row=[]
        for q in range(qrow*32,qrow*32+32):
            fill='0' if q<960 or q==1280 else 'c80' if q<1280 or q==1281 else '-'
            row.extend([fill]*16)
        t.blocks.extend([row.copy() for _ in range(16)])
    return t

class ExtendedTerrain(Terrain):
    def cell(self,x,z,l):
        if not (0<=x<EXTENT and 0<=z<EXTENT):raise ValueError('outside diagnostic grid')
        a,b=address(x,z,l);word=self.blocks[a][b]
        if word=='-':raise ValueError('omitted block')
        return int(word,16)


def build(root=ROOT):
    t=ExtendedTerrain(root);base=payload(t.blocks);assert base==(root/TABLE).read_bytes();original=raster(t)
    v,k,*_=tla_decode(root);water=np.isin(v,[1,2,3,4]).reshape(512,8,512,8).all((1,3))&k
    cells=water[128:,128:].copy();cells[:256,:256]&=np.isin(original,[1,2,3,4]).reshape(256,8,256,8).all((1,3))
    extend_blocks(t)
    donor=native_candidates(Terrain(root));masks=lookup(t);safe=maximum_filter((~cells).astype('uint8'),size=5,mode='constant',cval=1)==0;regions=[];edits=[]
    for name,w,h,i,mirror,band in SPECS:
        x0,z0,count=select(cells,w,h,i,mirror,band);f,m,forest=fields(w,h,i,mirror);ground=f>0;inland=distance_transform_edt(ground)*4>96;mountain=(m>0)&inland;trees=(forest>0)&inland&~mountain
        collision=np.ones((h//4,w//4),dtype='uint8')
        for iz,z in enumerate(range(z0,z0+h,32)):
            for ix,x in enumerate(range(x0,x0+w,32)):
                sl=np.s_[iz*8:(iz+1)*8,ix*8:(ix+1)*8];g=ground[sl];mm=mountain[sl];tt=trees[sl]
                if not g.any():continue
                assert safe[z//32,x//32],(name,x,z)
                if not g.all():tile=choose(g,donor['coast'],0x1b,0)
                elif mm.any():tile=choose(mm,donor['mountain'],0x3b if (ix+2*iz)%5 else 0xe3,0x1b)
                elif tt.any():tile=choose(tt,donor['forest'],0x1d9 if (ix+iz)%7 else 0x2a7,0x1b)
                else:tile=0x1b
                for l,new in [(0,tile),(1,0xc80)]:
                    a,b=address(x,z,l);old=int(t.blocks[a][b],16)
                    if old!=new:t.blocks[a][b]=format(new,'x');edits.append([x,z,l,old,new])
                collision[sl]=masks[tile]
        walk=(collision>=5)&(collision<=12);lab,n=label(walk);cnt=np.bincount(lab.ravel());cnt[0]=0;big=int(cnt.argmax());assert cnt[big]/walk.sum()>.94
        clear=distance_transform_edt(lab==big);zz,xx=np.unravel_index(clear.argmax(),clear.shape);zy=np.where(lab==big);fixture=[int(x0+xx*4+2),int(z0+zz*4+2)];extent=[int((zy[1].max()-zy[1].min()+1)*4),int((zy[0].max()-zy[0].min()+1)*4)]
        regions.append(dict(name=name,envelope=[x0,z0,x0+w,z0+h],candidate_placements=count,walkable_extent=extent,walkable_samples=int(walk.sum()),largest_component=int(cnt[big]),walking_fixture=fixture))
    result=payload(t.blocks)
    return t,base,result,dict(regions=regions,edited_cells=len(edits),old_grid_edited_cells=sum(x<8192 and z<8192 for x,z,*_ in edits),edits=edits,base_sha256=hashlib.sha256(base).hexdigest(),candidate_sha256=hashlib.sha256(result).hexdigest(),world_extent=EXTENT,warning='Experimental geometry only; all edited cells and 64px halos were confirmed strict water in registered TLA and TBS where applicable. Unpopulated extension cells are synthetic ocean, not TLA geography; sailing, natural access, story-state swaps, menu map and encounter policy not accepted.'),cells

def render(t,r,cells,out):
    pic=np.full((384,384,3),(50,56,66),np.uint8);pic[cells]=[33,79,112];pic[:256,:256][~cells[:256,:256]]=[128,146,101]
    for x,z,l,_,new in r['edits']:
        if l==0 and new:pic[z//32,x//32]=[103,214,199]
    img=Image.new('RGB',(960,1048),'#f4f5f6');img.paste(Image.fromarray(pic).resize((900,900),Image.Resampling.NEAREST),(30,70));d=ImageDraw.Draw(img);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);bf=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26);d.text((30,18),'ASHFALL | Expanded continent prototype',font=bf,fill='#18212c');d.rectangle((30,70,630,670),outline='white',width=2);d.text((42,80),'Original engine grid',font=f,fill='white',stroke_width=2,stroke_fill='#18212c')
    for region in r['regions']:
        x,z,X,Z=region['envelope'];d.rectangle((30+x/EXTENT*900,70+z/EXTENT*900,30+X/EXTENT*900,70+Z/EXTENT*900),outline='white',width=2);d.text((30+x/EXTENT*900,52+z/EXTENT*900),region['name'],font=f,fill='white',stroke_width=2,stroke_fill='#18212c');graphics(t,region['envelope']).save(out/(region['name'].lower()+'.png'))
    d.text((30,986),'Teal: authored terrain   Blue: confirmed water   Grey: excluded/unconfirmed',font=f,fill='#18212c');d.text((30,1010),'White square: original 8192px grid. Not an in-game overview.',font=f,fill='#18212c');img.save(out/'expanded-grid.png')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--apply',action='store_true');p.add_argument('--restore',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    if a.restore:
        original=(a.out/'original.tsv').read_bytes();r=json.loads((a.out/'report.json').read_text());assert hashlib.sha256(original).hexdigest()==r['base_sha256'];assert hashlib.sha256((ROOT/TABLE).read_bytes()).hexdigest()==r['candidate_sha256'];(ROOT/TABLE).write_bytes(original);return
    t,b,c,r,cells=build();(a.out/'report.json').write_text(json.dumps(r,indent=2)+'\n');render(t,r,cells,a.out)
    if a.apply:
        from naval_gaia_boundary import require_interior_placement
        require_interior_placement(t,r)
        (a.out/'original.tsv').write_bytes(b);(ROOT/TABLE).write_bytes(c)
    print(json.dumps({k:v for k,v in r.items() if k!='edits'},indent=2))
if __name__=='__main__':main()
