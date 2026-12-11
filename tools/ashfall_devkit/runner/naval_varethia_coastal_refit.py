#!/usr/bin/env python3
"""Pass 457 independent Varethia terrain refit, not Worldforge/Namaris.
Read actual TLA collision and stock TBS native donors. Preserve the exact
water/hull topology, existing blocked mountains, all upper words, and every
cell outside Varethia's own connected land. No new landing authorization.
"""
import argparse, hashlib, json, subprocess
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.ndimage import label, distance_transform_edt, binary_dilation, gaussian_filter
from PIL import Image
from naval_extended_world import ExtendedTerrain, address, payload, ROOT, TABLE
from naval_extended_overview import extended_raster
from naval_gaia_boundary import REGIONS, OFFSET, ANCHOR, interior_basin, check_regions
from naval_continents import lookup, graphics
from naval_shoreline import art
from tla_geography_audit import tla_decode, LAND

RECT=REGIONS['Varethia']
WATER=(1,2,3,4,6)
STOCK='09c1b067e4'
# Source gSceneEntrances 9, 15/20, 58 respectively; cropped survey windows.
REFS=[('Indra / Madra (entrance 9)',(9600,8800,10900,10000)),('Osenia / Garoh and Alhafra (15, 20)',(10700,9000,12400,11200)),('Hesperia / Shaman Village (58)',(6900,5000,8200,6500))]

def sha(b):return hashlib.sha256(b).hexdigest()
def main_land(a):
    ll,n=label(np.isin(a,LAND)); c=np.bincount(ll.ravel());c[0]=0;return ll==c.argmax()
def crop(a,rect):
    x,z,X,Z=rect; return a[z//4:Z//4,x//4:X//4]
def shore_stats(a,rect):
    l=main_land(a); d=distance_transform_edt(l)*4; w=np.isin(a,WATER); s,n=label((a==5)&l);counts=np.bincount(s.ravel());counts[0]=0; rows=[]
    for i in np.argsort(counts)[::-1]:
        if counts[i]<8:break
        p=s==i; adjacent=p&binary_dilation(w)
        if not adjacent.any():continue
        yy,xx=np.where(p); x,z,_,_=rect
        # Number of four-neighbor sand/water edges, not straight-line length.
        edge=0
        for dy,dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            shifted=np.roll(w,(dy,dx),(0,1))
            if dy: shifted[0 if dy==1 else -1,:]=False
            if dx: shifted[:,0 if dx==1 else -1]=False
            edge+=int((p&shifted).sum())
        rows.append(dict(samples=int(counts[i]),area_px2=int(counts[i]*16),bounds_px=[int((xx.max()-xx.min()+1)*4),int((yy.max()-yy.min()+1)*4)],max_inland_depth_px=round(float(d[p].max()),1),water_contact_edge_px=edge*4,center=[int(x+xx.mean()*4),int(z+yy.mean()*4)]))
    return dict(rect=rect,land_samples=int(l.sum()),sand_samples=int(((a==5)&l).sum()),sand_components_touching_water=len(rows),terrain_counts={str(i):int((a[l]==i).sum()) for i in np.unique(a[l])},largest_coastal_sand=rows[:12])

def native_seen():
    rows=[r.split() for r in subprocess.check_output(['git','show',STOCK+':'+str(TABLE)],cwd=ROOT,text=True).splitlines()];c=Counter()
    for z in range(0,8192,32):
        for x in range(0,8192,32):
            q=z//512*16+x//512;a,b=q//32*16+z%512//32,q%32*16+x%512//32;q+=320;c1,d=q//32*16+z%512//32,q%32*16+x%512//32
            if rows[c1][d]=='c80':
                k=int(rows[a][b],16)
                if k<65536:c[k]+=1
    return c

def refit(t):
    base=extended_raster(t);a=crop(base,RECT);land=main_land(a);dist=distance_transform_edt(land)*4
    x0,z0,X,Z=RECT;yy,xx=np.mgrid[z0:Z:4,x0:X:4];xx=xx+2;yy=yy+2
    # Separate beaches: north bay, east-southeast crescent, southwest shore,
    # west berth. Vary width along each reach, leaving rock between them.
    beach=np.zeros(a.shape,float)
    for cx,cz,rx,rz,depth in [(9070,3475,260,175,84),(9490,4710,230,340,104),(8400,5200,310,175,92),(7885,3915,170,245,80)]:
        influence=1-((xx-cx)/rx)**2-((yy-cz)/rz)**2
        beach=np.maximum(beach,depth*np.clip(influence,0,1)**.42)
    beach+=np.where(beach>0,5*np.sin(xx/33+yy/49)+4*np.cos(xx/57-yy/27),0)
    # Use native dark low woodland (8), dense forest (9) and open grassy
    # lanes; widen irregular woodland margins without changing mountain walls.
    oldforest=(a==9)&land; fd=distance_transform_edt(~oldforest)*4
    noise=np.sin(xx/85+yy/143)+.65*np.cos(yy/77-xx/119)+.3*np.sin(xx/37+yy/43)
    woods=land&(dist>64)&(a!=14)&(a!=15)&(fd<32+32*noise)&~oldforest
    # Additional lowland groves break up the monotonous grass plains, not a
    # continuous ring around the old forest. Ellipses are modulated by two
    # spatial frequencies so they taper into walkable grass on every side.
    groves=np.full(a.shape,-10.)
    for cx,cz,rx,rz in [(7860,4585,88,150),(7935,4845,105,82),(8625,3475,115,75),(8740,3640,68,95),(9290,4250,92,96),(8890,5120,105,70),(8275,4950,60,62)]:
        field=1-((xx-cx)/rx)**2-((yy-cz)/rz)**2+.22*noise
        groves=np.maximum(groves,field)
    woods|=land&(dist>44)&np.isin(a,[7,8])&(groves>0)
    # Coastal sand excludes the old mountain/forest core and dense tree belt.
    desired=a.copy();desired[woods]=8
    desired[woods&(groves>.57)&(dist>80)]=9
    sand=land&(dist<=beach)&(beach>0)&np.isin(a,[5,7,8])
    desired[sand]=5
    # Forest glades (not isolated single tiles); retain most old forest.
    for cx,cz,rx,rz in [(8550,3710,85,54),(8150,3900,54,76),(9175,4675,75,90),(8900,4510,55,70)]:
        glade=oldforest&((((xx-cx)/rx)**2+((yy-cz)/rz)**2)<1)
        desired[glade]=8
    masks=lookup(t);rgb=art(t);seen=native_seen();allids=np.array(sorted(seen));wet=np.isin(masks,WATER);blocked=np.isin(masks,[14,15]);walk=np.isin(masks,[5,7,8,9]);
    h,w=a.shape[0]//8,a.shape[1]//8;ids=np.array([[t.cell(x,z,0)&65535 for x in range(x0,X,32)] for z in range(z0,Z,32)]); old=ids.copy();candidates={};unary={}
    edges=np.stack([rgb[:,:2].mean(1),rgb[:,-2:].mean(1),rgb[:,:,:2].mean(2),rgb[:,:,-2:].mean(2)],axis=1)
    for j in range(1,h-1):
        for i in range(1,w-1):
            sl=np.s_[j*8:(j+1)*8,i*8:(i+1)*8];idx=ids[j,i];orig=a[sl];goal=desired[sl]
            if not land[sl].any() or (np.isin(orig,LAND)&~land[sl]).any() or t.cell(x0+i*32,z0+j*32,1)!=0xc80:continue
            if t.cell(x0+i*32,z0+j*32,0)!=idx or not np.array_equal(masks[idx],orig):continue
            # Existing mountain and all water sample codes are immutable.
            if blocked[idx].any():continue
            if not (goal!=orig).any():continue
            # Match every sample's walkability and every water code. No new land.
            c=allids[np.all(wet[allids]==wet[idx],axis=(1,2))&np.all(walk[allids]==walk[idx],axis=(1,2))]
            fixed=~walk[idx];c=c[np.all(masks[c][:,fixed]==masks[idx][fixed],axis=1)];c=np.unique(np.r_[c,idx])
            # Target mismatch weighted to prefer smooth joins, but exact water topology is hard-gated.
            err=(masks[c]!=goal).mean((1,2))*2200
            # Keep candidate search local and reject low-quality matches.
            order=np.argsort(err)[:min(32,len(c))];c=c[order];err=err[order]
            if idx not in c:c=np.r_[c,idx];err=np.r_[err,(orig!=goal).mean()*2200]
            candidates[j,i]=c;unary[j,i]=err+np.where(c==idx,0,2)
    for iteration in range(8):
        for j,i in (candidates if iteration%2==0 else reversed(list(candidates))):
            c=candidates[j,i];cost=unary[j,i].copy()
            for k,(dy,dx,op) in enumerate([(-1,0,1),(1,0,0),(0,-1,3),(0,1,2)]):
                cost+=np.mean((edges[c,k]-edges[ids[j+dy,i+dx],op])**2,axis=(1,2))*.095
                # Additional native ground-type edge match, avoiding artificial seams.
                side=(lambda v:v[:,0,:]) if k==0 else (lambda v:v[:,-1,:]) if k==1 else (lambda v:v[:,:,0]) if k==2 else (lambda v:v[:,:,-1])
                other=masks[ids[j+dy,i+dx]][None]
                opp=(lambda v:v[:,-1,:]) if k==0 else (lambda v:v[:,0,:]) if k==1 else (lambda v:v[:,:,-1]) if k==2 else (lambda v:v[:,:,0])
                cost+=np.mean(side(masks[c])!=opp(other),axis=1)*75
            ids[j,i]=c[np.argmin(cost)]
    edits=[]
    for j,i in zip(*np.where(old!=ids)):
        x,z=x0+int(i)*32,z0+int(j)*32;row,col=address(x,z,0);prev,new=int(old[j,i]),int(ids[j,i]);assert int(t.blocks[row][col],16)==prev;t.blocks[row][col]=f'{new:x}';edits.append([x,z,0,prev,new])
    new=extended_raster(t);b=crop(new,RECT);changed=base!=new
    permitted=np.zeros(base.shape,bool);permitted[z0//4:Z//4,x0//4:X//4]=land
    assert not changed[~permitted].any();assert np.array_equal(np.isin(base,WATER),np.isin(new,WATER));assert np.array_equal(base[np.isin(base,WATER)],new[np.isin(base,WATER)]);assert np.array_equal(np.isin(base,[14,15]),np.isin(new,[14,15]));assert np.array_equal(np.isin(base,[5,7,8,9,10,11,12]),np.isin(new,[5,7,8,9,10,11,12]));assert edits
    return base,new,edits

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);p.add_argument('--apply',action='store_true');args=p.parse_args();out=args.out;out.mkdir(parents=True,exist_ok=True)
    t=ExtendedTerrain(block_rows=656);original=payload(t.blocks);assert original==(ROOT/TABLE).read_bytes();graphics(t,RECT).save(out/'varethia-before.png')
    v,k,*_=tla_decode();known=np.repeat(np.repeat(k,8,0),8,1);refs=[]
    for name,r in REFS:
        a=crop(v,r);assert crop(known,r).all(),name;refs.append(dict(name=name,**shore_stats(a,r)))
    basin=interior_basin(v,known,tuple(p+OFFSET for p in ANCHOR))[OFFSET//4:,OFFSET//4:];base,new,edits=refit(t)
    gates=check_regions(new,basin,{'Varethia':RECT});assert gates[0]['passes_boundary_gate'] and gates[0]['passes_buffer_gate'];after=payload(t.blocks)
    before_stats=shore_stats(crop(base,RECT),RECT);after_stats=shore_stats(crop(new,RECT),RECT);assert after_stats['sand_samples']>before_stats['sand_samples']*2;assert max(x['max_inland_depth_px'] for x in after_stats['largest_coastal_sand'])>=64
    report=dict(source_sha256=sha(original),candidate_sha256=sha(after),native_stock_donor_commit=STOCK,references=refs,before=before_stats,after=after_stats,edited_cells=len(edits),edits=edits,gaia_gate=gates,unchanged_water_codes=True,unchanged_walkability=True,unchanged_mountains=True,unchanged_outside_varethia_component=True,scope='Existing Varethia, independent naval candidate; no Worldforge, Namaris, geography, ship authorization or landing changes. Static native-source metrics; not native playtest.')
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n');(out/'blocks.original').write_bytes(original);(out/'blocks.corrected').write_bytes(after);graphics(t,RECT).save(out/'varethia-after.png')
    if args.apply:(ROOT/TABLE).write_bytes(after)
    print(json.dumps({k:v for k,v in report.items() if k not in ('edits','references','before','after')},indent=2));print('sand',before_stats['sand_samples'],'->',after_stats['sand_samples']);print('largest coastal sand',after_stats['largest_coastal_sand'][:5])
if __name__=='__main__':main()
