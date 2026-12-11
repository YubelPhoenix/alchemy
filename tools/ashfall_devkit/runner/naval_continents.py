#!/usr/bin/env python3
"""Experimental authored western regions, using native TBS metatile pairs.
Default world TSV is unchanged unless --apply is explicitly requested.
"""
import argparse, json, hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.ndimage import label, distance_transform_edt
from PIL import Image, ImageDraw, ImageFont
from naval_terrain import Terrain, ROOT
from naval_landmass import raster

# Bounds on the 32px world-cell lattice; these are design envelopes.
REGIONS = [('Western Reach', (1824, 1152, 3456, 2784)), ('Southern Reach', (2112, 3360, 3552, 4640))]
TABLE = Path('games/tbs/src/map/world/blocks.tsv')
ART = Path('games/tbs/src/graphics/world_map')

def ell(x,y,cx,cy,rx,ry,angle=0):
    c,s=np.cos(angle),np.sin(angle); a=x-cx;b=y-cy
    return 1-((a*c+b*s)/rx)**2-((-a*s+b*c)/ry)**2

def shape(i,x,y):
    # Distinct silhouettes: irregular northwest peninsula and sheltered eastern bay;
    # second landmass is a tilted crescent with a long southern ridge.
    if i==0:
        f=np.maximum.reduce([ell(x,y,-.15,-.05,.72,.83,-.4),ell(x,y,.37,-.35,.49,.43,.6),ell(x,y,-.58,-.52,.38,.28,-.35),ell(x,y,.15,.65,.38,.31,.4)])
        f=np.minimum(f,-ell(x,y,.83,.20,.53,.27,-.55)); f=np.minimum(f,-ell(x,y,-.70,.62,.28,.18,.3))
        mt=np.maximum(ell(x,y,-.29,-.19,.25,.57,-.44),ell(x,y,.02,-.48,.21,.23,.4))
        forest=np.maximum.reduce([ell(x,y,.25,-.25,.27,.39,.2),ell(x,y,-.40,.33,.32,.19,-.4),ell(x,y,.13,.54,.24,.15)])
    else:
        f=np.maximum.reduce([ell(x,y,-.2,.03,.77,.79,-.56),ell(x,y,.45,.28,.42,.49,-.48),ell(x,y,.35,-.52,.43,.25,.52)])
        f=np.minimum(f,-ell(x,y,.66,-.13,.45,.30,-.3));f=np.minimum(f,-ell(x,y,-.77,-.50,.24,.25,.3))
        mt=np.maximum(ell(x,y,-.22,.19,.26,.49,-.9),ell(x,y,.20,.48,.32,.20,.4))
        forest=np.maximum.reduce([ell(x,y,-.38,-.24,.32,.32,-.4),ell(x,y,.34,.06,.22,.21),ell(x,y,.22,-.52,.20,.11)])
    ripple=.027*np.sin(19*x+9*y)+.018*np.sin(29*y-11*x)+.013*np.sin(47*x+31*y)
    return f+ripple,mt+.035*np.sin(14*x+12*y),forest+.035*np.sin(20*x-15*y)

def lookup(t):
    a=np.asarray(t.tiles,dtype=np.uint8); b=np.asarray(t.metatiles,dtype=np.int32)
    return a[b].reshape(-1,2,2,4,4).transpose(0,1,3,2,4).reshape(-1,8,8)

def address(x,z,l):
    q=z//512*16+x//512+l*320
    return (q//32*16+z%512//32,q%32*16+x%512//32)

def native_candidates(t):
    masks=lookup(t)
    seen=Counter(t.cell(x,z,0)&0xffff for z in range(0,8192,32) for x in range(0,8192,32) if t.cell(x,z,1)==0xc80)
    result={}
    for name,one,zero in [('coast',(5,7,8),(1,2,3,4,6)),('forest',(9,),(5,7,8)),('mountain',(14,15),(5,7,8))]:
        ids=[]
        for k,n in seen.items():
            v=masks[k]; p=np.isin(v,one);q=np.isin(v,zero)
            if n>=1 and (p|q).all() and p.any() and q.any() and label(p)[1]==1 and label(q)[1]==1: ids.append(k)
        result[name]=(np.array(ids),np.isin(masks[ids],one))
    return result

def choose(mask,group,solid,empty):
    if mask.all():return solid
    if not mask.any():return empty
    ids,patterns=group
    # Edge fidelity outweighs interior mismatch: shared native coastline edges.
    weights=np.ones((8,8));weights[[0,-1],:]=3;weights[:,[0,-1]]=3
    scores=((patterns!=mask)*weights).sum(axis=(1,2))
    return int(ids[np.argmin(scores)])

def generate(t, regions=REGIONS, require_rectangle=True):
    src=raster(t); candidates=native_candidates(t); edits=[]; reports=[]
    for i,(name,(x0,z0,x1,z1)) in enumerate(regions):
        if require_rectangle:
            assert np.isin(src[z0//4:z1//4,x0//4:x1//4],[1,2,3,4]).all(),name
            assert np.isin(src[(z0-128)//4:(z1+128)//4,(x0-128)//4:(x1+128)//4],[1,2,3,4]).all(),name
        xs=(np.arange(x0,x1,4)+2-(x0+x1)/2)/((x1-x0)/2); zs=(np.arange(z0,z1,4)+2-(z0+z1)/2)/((z1-z0)/2)
        xx,zz=np.meshgrid(xs,zs);f,m,forest=shape(i,xx,zz)
        ground=f>0; inland=distance_transform_edt(ground)*4>96
        mountain=(m>0)&inland; trees=(forest>0)&inland&~mountain
        for iz,z in enumerate(range(z0,z1,32)):
            for ix,x in enumerate(range(x0,x1,32)):
                sl=np.s_[iz*8:(iz+1)*8,ix*8:(ix+1)*8];g=ground[sl]; mm=mountain[sl]; tt=trees[sl]
                if not g.any():continue
                assert np.isin(src[z//4:z//4+8,x//4:x//4+8],[1,2,3,4]).all(),(name,x,z)
                if not g.all(): tile=choose(g,candidates['coast'],0x1b,0)
                elif mm.any(): tile=choose(mm,candidates['mountain'],0x3b if (ix+2*iz)%5 else 0xe3,0x1b)
                elif tt.any():tile=choose(tt,candidates['forest'],0x1d9 if (ix+iz)%7 else 0x2a7,0x1b)
                else:tile=0x1b
                # Explicitly no donor event flags or encounter metadata copied.
                for l,new in [(0,tile),(1,0xc80)]:
                    old=t.cell(x,z,l)
                    if old!=new:edits.append([x,z,l,old,new])
        reports.append(dict(name=name,envelope=[x0,z0,x1,z1]))
    return edits,reports

def apply_edits(t,edits,reverse=False):
    for x,z,l,old,new in edits:
        a,b=address(x,z,l);expected,replacement=(new,old) if reverse else (old,new)
        assert int(t.blocks[a][b],16)==expected,(x,z,l)
        t.blocks[a][b]=format(replacement,'x')

def graphics(t,rect):
    x0,z0,x1,z1=rect; banks=[]
    for s in 'abcd':
        p=Image.open(ROOT/ART/f'tiles_{s}.png');banks.append(np.array(p))
    palette=np.array(Image.open(ROOT/ART/'palette_a.png').getpalette(),dtype=np.uint8).reshape(-1,3)
    ts=np.concatenate([b.reshape(8,8,16,8).transpose(0,2,1,3).reshape(-1,8,8) for b in banks])
    met=np.asarray(t.metatiles);tiles=[ts[met+256*l].reshape(-1,2,2,8,8).transpose(0,1,3,2,4).reshape(-1,16,16) for l in (0,1)]
    im=np.zeros(((z1-z0)//2,(x1-x0)//2),dtype=np.uint8)
    for z in range(z0,z1,32):
        for x in range(x0,x1,32):
            a,b=(z-z0)//2,(x-x0)//2;lo=tiles[0][t.cell(x,z,0)&0xffff];up=tiles[1][t.cell(x,z,1)&0xffff];im[a:a+16,b:b+16]=np.where(up,up,lo)
    return Image.fromarray(palette[im])

def validate(t,baseline,edits,reports):
    m=raster(t);change=(m!=baseline); permitted=np.zeros(m.shape,bool)
    for r in reports:
        x0,z0,x1,z1=r['envelope']; permitted[z0//4:z1//4,x0//4:x1//4]=1
        v=m[z0//4:z1//4,x0//4:x1//4];walk=(v>=5)&(v<=12); lab,n=label(walk);cnt=np.bincount(lab.ravel());cnt[0]=0;big=int(cnt.argmax()); zz,xx=np.where(lab==big)
        r.update(walkable_samples=int(walk.sum()),largest_walkable_component=int(cnt[big]),component_count=int(n),components_at_least_one_cell=int((cnt>=64).sum()),walkable_extent=[int((xx.max()-xx.min()+1)*4),int((zz.max()-zz.min()+1)*4)],walkable_area_world_px2=int(walk.sum()*16),blocked_mountain_samples=int(np.isin(v,[14,15]).sum()))
        # A diagnostic walking start in largest connected component, safely away from shore/mountains.
        clear=distance_transform_edt(lab==big);z,x=np.unravel_index(clear.argmax(),clear.shape);r['walking_fixture']=[int(x0+x*4+2),int(z0+z*4+2)]
        assert cnt[big]/walk.sum()>.94, r
    assert not change[~permitted].any()
    return dict(edited_cells=len(edits),changed_collision_samples=int(change.sum()),regions=reports,unchanged_outside_envelopes=True,warning='Experimental terrain only; no ownership, landing, encounters, overview or scene entrances enabled.')

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--apply',action='store_true');p.add_argument('--apply-manifest',type=Path);p.add_argument('--restore',type=Path);a=p.parse_args();t=Terrain();path=ROOT/TABLE
    if a.restore or a.apply_manifest:
        reverse=bool(a.restore);d=json.loads((a.restore or a.apply_manifest).read_text());before=d['candidate_sha256' if reverse else 'base_sha256'];after=d['base_sha256' if reverse else 'candidate_sha256'];assert hashlib.sha256(path.read_bytes()).hexdigest()==before,'wrong base terrain';apply_edits(t,d['edits'],reverse);payload=('\n'.join('\t'.join(row) for row in t.blocks)+'\n').encode();assert hashlib.sha256(payload).hexdigest()==after,'unexpected output bytes';path.write_bytes(payload);return
    base=raster(t);edits,reports=generate(t);apply_edits(t,edits);report=validate(t,base,edits,reports);a.out.mkdir(parents=True,exist_ok=True)
    report['edits']=edits;(a.out/'continents.json').write_text(json.dumps(report,indent=2)+'\n')
    for name,rect in REGIONS:graphics(t,rect).save(a.out/(name.lower().replace(' ','-')+'.png'))
    graphics(t,(1536,896,3840,4864)).resize((768,1323),Image.Resampling.NEAREST).save(a.out/'western-regions-native-tiles.png')
    if a.apply:path.write_text('\n'.join('\t'.join(row) for row in t.blocks)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='edits'},indent=2))
if __name__=='__main__':main()
