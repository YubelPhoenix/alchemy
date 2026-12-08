#!/usr/bin/env python3
"""Experimental art pass for authored eastern coasts; never edits vanilla land.
Adds native shallow/mid/deep water transitions and selects collision-equivalent
coast donors by visual adjacency. Requires the pristine authored-world report.
No palette or global metatile edits. Generated region cells only, original water
halo only; land/water classification is invariant at 4px collision resolution.
"""
import argparse, json, hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from PIL import Image
from naval_continents import ROOT, ART, TABLE, lookup, native_candidates, graphics
from naval_terrain import Terrain
from naval_extended_world import address, payload, build, ExtendedTerrain

WATER = [1,2,3,4,6]
STRICT = [1,2,3,4]

def art(t,root=ROOT):
    banks=[np.asarray(Image.open(root/ART/f'tiles_{s}.png')) for s in 'ab']
    ts=np.concatenate([b.reshape(8,8,16,8).transpose(0,2,1,3).reshape(-1,8,8) for b in banks])
    pal=np.asarray(Image.open(root/ART/'palette_a.png').getpalette(),dtype=np.float32).reshape(-1,3)
    return pal[ts[np.asarray(t.metatiles)].reshape(-1,2,2,8,8).transpose(0,1,3,2,4).reshape(-1,16,16)]

def retile(t, original, report, confirmed, *, root=ROOT):
    masks=lookup(original); rgb=art(original,root)
    water=np.isin(masks,WATER)
    seen=Counter(original.cell(x,z,0)&0xffff for z in range(0,8192,32) for x in range(0,8192,32) if original.cell(x,z,1)==0xc80)
    # Exclude unusual dark reef/rock art and event-specific high-ID variants from ocean donors.
    ocean=np.array(sorted(i for i in seen if i<0x200 and np.isin(masks[i],[1,2,3]).all()))
    coast=np.asarray(native_candidates(original)['coast'][0]); coast=coast[np.argsort(coast)]
    edges=np.stack([rgb[:,:2].mean(1),rgb[:,-2:].mean(1),rgb[:,:,:2].mean(2),rgb[:,:,-2:].mean(2)],axis=1)
    edges=gaussian_filter1d(edges,1.3,axis=2)
    changes=[]; summaries=[]
    for reg in report['regions']:
        name=reg['name']; x0,z0,x1,z1=reg['envelope']; x0-=128;z0-=128;x1=min(12288,x1+128);z1=min(12288,z1+128)
        xs=list(range(x0,x1,32));zs=list(range(z0,z1,32)); h,w=len(zs),len(xs)
        ids=np.asarray([[t.cell(x,z,0)&0xffff for x in xs] for z in zs]); before=ids.copy()
        originalids=np.asarray([[original.cell(x,z,0)&0xffff if x<8192 and z<8192 else 0 for x in xs] for z in zs])
        authored=set((x,z) for x,z,l,old,new in report['edits'] if l==0 and new)
        # Distances measured to the *actual* authored coastline, not abstract shape.
        land=np.zeros((h,w,8,8),bool)
        for j,z in enumerate(zs):
            for i,x in enumerate(xs):
                if (x,z) in authored:land[j,i]=~water[ids[j,i]]
        dist=distance_transform_edt(~land.transpose(0,2,1,3).reshape(h*8,w*8))*4
        d=dist.reshape(h,8,w,8).transpose(0,2,1,3)
        # Native depth progression: shallow nearest coast, mid-water, deep ocean.
        desired=np.where(d<=28,3,np.where(d<=68,2,1))
        candidates={};unary={}
        for j,z in enumerate(zs):
            for i,x in enumerate(xs):
                if not (0<j<h-1 and 0<i<w-1):continue
                idx=ids[j,i]
                if (x,z) in authored and water[idx].any() and not water[idx].all():
                    # No changes to the exact land/water mask. Prefer ordinary green coast, not reef/dark-rock donor.
                    c=coast[np.all(water[coast]==water[idx],axis=(1,2))]
                    c=np.unique(np.append(c,idx))
                    # Preserve existing land collision type too (not just walkability).
                    c=c[np.all(np.where(water[idx],True,masks[c]==masks[idx]),axis=(1,2))]
                    m=water[idx]
                    cost=np.mean((masks[c][:,m].astype(float)-desired[j,i][m])**2,axis=1)*140
                    # Suppress the dark-water reef bank; original selected tile is allowed if no equivalent.
                    cost+=np.where(c>=0x200,90,0)
                elif (d[j,i].min()<=104 and water[idx].all() and np.isin(masks[idx],STRICT).all() and
                    np.isin(masks[originalids[j,i]],STRICT).all() and confirmed[z//32,x//32] and t.cell(x,z,1)==0xc80 and
                    (x>=8192 or z>=8192 or original.cell(x,z,1)==0xc80)):
                    c=np.unique(np.append(ocean,idx));cost=np.mean((masks[c].astype(float)-desired[j,i])**2,axis=(1,2))*240
                else:continue
                # small bias towards original to avoid gratuitous replacements.
                cost+=np.where(c==idx,0,2)
                candidates[j,i]=c;unary[j,i]=cost
        def err(c,j,i):
            e=unary[j,i].copy()
            for side,(dj,di,op) in enumerate([(-1,0,1),(1,0,0),(0,-1,3),(0,1,2)]):
                e+=np.mean((edges[c,side]-edges[ids[j+dj,i+di],op])**2,axis=(1,2))*.48
            return e
        for _ in range(7):
            for j,i in (candidates if _%2==0 else reversed(list(candidates))):
                c=candidates[j,i];ids[j,i]=c[np.argmin(err(c,j,i))]
        for j,z in enumerate(zs):
            for i,x in enumerate(xs):
                old,new=int(before[j,i]),int(ids[j,i]);
                if old==new:continue
                assert np.array_equal(water[old],water[new]),(name,x,z)
                assert np.array_equal(masks[old][~water[old]],masks[new][~water[new]])
                a,b=address(x,z,0); assert int(t.blocks[a][b],16)==old
                t.blocks[a][b]=format(new,'x');changes.append([x,z,0,old,new])
        summaries.append(dict(name=name,changed_cells=int((ids!=before).sum()),coast_replacements=int(((ids!=before)&~water[before].all((2,3))).sum()),water_replacements=int(((ids!=before)&water[before].all((2,3))).sum())))
    return dict(regions=summaries,edits=changes,land_water_topology_unchanged=True,non_water_collision_unchanged=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    original=Terrain();t,b,c,r,cells=build(); result=retile(t,original,r,cells)
    new=payload(t.blocks);result.update(before_sha256=hashlib.sha256(c).hexdigest(),after_sha256=hashlib.sha256(new).hexdigest());(a.out/'report.json').write_text(json.dumps(result,indent=2)+'\n');(a.out/'blocks.corrected').write_bytes(new)
    graphics(t,(7776,3776,8192,4096)).resize((832,640),Image.Resampling.NEAREST).save(a.out/'vey-after.png')
    print(json.dumps({k:v for k,v in result.items() if k!='edits'},indent=2))
if __name__=='__main__':main()
