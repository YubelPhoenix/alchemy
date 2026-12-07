#!/usr/bin/env python3
"""Exact Pass 457 terrain delta: remove rejected exterior Namaris, correct one
Varethian native coastal cell and hide exterior extension water on test chart.
Reversible; only applies to the pinned pre-quarantine terrain and chart.
No new shipping bounds or landing authorization. Retains the old art in output.
"""
import argparse, hashlib, json
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image
from naval_gaia_boundary import OFFSET, ANCHOR, REGIONS, interior_basin, check_regions
from naval_extended_world import ExtendedTerrain, address, payload, ROOT, TABLE
from naval_extended_overview import extended_raster, PICTURE, LEFT, TOP, WIDTH, HEIGHT
from tla_geography_audit import tla_decode, LAND

BASE='97f1d1dede47ed984069cda6f6afd81e231e3b9c01071d7f6a930d8d5dc5d656'
def digest(b):return hashlib.sha256(b).hexdigest()

def candidate(root=ROOT):
    t=ExtendedTerrain(root,block_rows=656);original=payload(t.blocks);assert digest(original)==BASE,'unexpected world source'
    old=extended_raster(t);v,k,*_=tla_decode(root);basin=interior_basin(v,np.repeat(np.repeat(k,8,0),8,1),tuple(p+OFFSET for p in ANCHOR))[1024:,1024:]
    edits=[]
    def change(x,z,l,new,expected=None):
        a,b=address(x,z,l);prev=int(t.blocks[a][b],16)
        if expected is not None:assert prev==expected,(x,z,l,prev)
        if prev!=new:edits.append([x,z,l,prev,new]);t.blocks[a][b]=format(new,'x')
    # Old Namaris was entirely in extension-only synthetic terrain. Restore
    # its cells and original 128px shoreline halo to default synthetic ocean.
    x,z,X,Z=REGIONS['Namaris'];q=(x-128,z-128,min(X+128,12288),min(Z+128,12288));a,b,c,d=q
    assert a>=8192 and b>=8192
    for zz in range(b,d,32):
        for xx in range(a,c,32):
            for l,new in [(0,0),(1,0xc80)]:change(xx,zz,l,new)
    # Native coast donor 0x18 cuts back only the protrusion, no new land.
    change(9184,3552,0,0x18,0xa87)
    new=extended_raster(t);landold=np.isin(old,LAND);landnew=np.isin(new,LAND)
    permitted=np.zeros(old.shape,bool);permitted[b//4:d//4,a//4:c//4]=True;permitted[3552//4:3552//4+8,9184//4:9184//4+8]=True
    assert not (old[~permitted]!=new[~permitted]).any()
    assert not (landnew&~landold).any()
    assert not landnew[b//4:d//4,a//4:c//4].any()
    checks=check_regions(new,basin,{'Varethia':REGIONS['Varethia']})
    assert checks[0]['passes_boundary_gate'] and checks[0]['passes_buffer_gate'],checks
    # Only hide chart bins in the extension which contain no verified interior
    # sea. Preserve the original engine grid, chart legend, all native colors.
    pic=(root/PICTURE).read_bytes();im=Image.open(BytesIO(pic));assert im.mode=='P' and im.size==(240,160)
    pixels=np.array(im);p=pixels.copy()
    xs=(np.arange(WIDTH+1)*3072+WIDTH-1)//WIDTH;zs=(np.arange(HEIGHT+1)*3072+HEIGHT-1)//HEIGHT
    hidden=0
    for j in range(HEIGHT):
        for i in range(WIDTH):
            x0,x1=xs[i:i+2];z0,z1=zs[j:j+2]
            if x0<2048 and z0<2048:continue
            if basin[z0:z1,x0:x1].any():continue
            if p[TOP+j,LEFT+i]!=12: p[TOP+j,LEFT+i]=12;hidden+=1
    assert np.array_equal(p[:TOP],pixels[:TOP]) and np.array_equal(p[TOP+HEIGHT:],pixels[TOP+HEIGHT:])
    im.putdata(p.ravel());buf=BytesIO();im.save(buf,format='PNG');picnew=buf.getvalue()
    newbytes=payload(t.blocks)
    report={'source_sha256':digest(original),'world_candidate_sha256':digest(newbytes),'picture_source_sha256':digest(pic),'picture_candidate_sha256':digest(picnew),'quarantine_envelope':list(q),'edits':edits,'removed_namaris_land_samples':int(landold[b//4:d//4,a//4:c//4].sum()),'varethia_land_samples_removed':int((landold&~landnew)[3552//4:3552//4+8,9184//4:9184//4+8].sum()),'varethia_gate':checks[0],'chart_pixels_hidden':hidden,'unchanged_collision_outside_quarantine_and_one_cell':True,'new_land_samples':0,'travel_enabled':False,'warning':'Synthetic extension reverted, not restored native TLA terrain. Existing runtime pilot still uses prior narrow limits. No Namaris relocation approved.'}
    return report,original,newbytes,pic,picnew

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);p.add_argument('--apply',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    r,b,c,p,q=candidate();(a.out/'report.json').write_text(json.dumps(r,indent=2)+'\n')
    for name,val in [('blocks.original',b),('blocks.corrected',c),('picture.original.png',p),('picture.corrected.png',q)]: (a.out/name).write_bytes(val)
    if a.apply:
        assert (ROOT/TABLE).read_bytes()==b and (ROOT/PICTURE).read_bytes()==p
        (ROOT/TABLE).write_bytes(c);(ROOT/PICTURE).write_bytes(q)
    print(json.dumps({k:v for k,v in r.items() if k!='edits'},indent=2))
if __name__=='__main__':main()
