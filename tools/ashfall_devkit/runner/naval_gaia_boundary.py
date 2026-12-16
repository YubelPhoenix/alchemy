#!/usr/bin/env python3
"""Conservative eastern sea placement gate, not a reconstruction of Gaia Falls art.
The decoded native TLA collision basin must connect to the registered mainland
water anchor. Exterior water beyond the enclosing terrain is not usable even
when its tiles have ordinary water collision. Registration is provisional.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import label, minimum_filter, maximum_filter
from scipy.signal import fftconvolve
from PIL import Image, ImageDraw, ImageFont
from tla_geography_audit import tla_decode, LAND
from naval_extended_world import ExtendedTerrain, fields, ROOT
from naval_extended_overview import extended_raster

OFFSET = 4096
ANCHOR = (6216, 3000)  # TBS coordinates, registered in TLA below
REGIONS = {'Varethia': (7648,3296,9696,5344), 'Namaris': (9568,9472,11872,12032)}


def interior_basin(v, known, anchor, clearance=5):
    """Four-connected collision-safe water at a known interior anchor."""
    water = known & np.isin(v, (1,2,3,4,6))
    labels, _ = label(minimum_filter(water, size=clearance, mode='constant', cval=0))
    x,z = anchor
    component = labels[z//4,x//4]
    if not component:
        raise ValueError('Interior anchor is not verified navigable water')
    return labels == component


def placement_options(allowed, width, height):
    """Namaris shape with a 64-pixel strict-water buffer; non-mutating."""
    core = fields(width,height,1,False)[0] > 0
    core = core.reshape(height//32,8,width//32,8).any((1,3))
    halo = maximum_filter(np.pad(core,2),size=5)
    bad = np.rint(fftconvolve((~allowed).astype(float),halo[::-1,::-1].astype(float),mode='valid'))
    z,x = np.where(bad == 0)
    # Prefer separation from the existing eastern continent, not just largest extent.
    candidates = sorted(zip(x,z),key=lambda p:((p[0]+2+width/64)-230)**2+((p[1]+2+height/64)-205)**2)
    options=[]
    for a,b in candidates:
        assert allowed[b:b+halo.shape[0],a:a+halo.shape[1]][halo].all()
        x0,z0=int((a+2)*32),int((b+2)*32)
        if any(abs(x0-q[0])<width and abs(z0-q[1])<height for q in options):continue
        options.append([x0,z0,x0+width,z0+height])
        if len(options)==3:break
    return {'size':[width,height],'candidate_count':len(candidates),'sample_envelopes':options}


def check_regions(m, registered, regions, buffer_px=64):
    """Reject any authored land outside the connected interior water basin."""
    if m.shape != registered.shape or buffer_px < 0 or buffer_px % 4:
        raise ValueError('incompatible grid or buffer')
    rows=[]
    for name,(x,z,X,Z) in regions.items():
        if not (0 <= x < X <= m.shape[1]*4 and 0 <= z < Z <= m.shape[0]*4):
            raise ValueError(f'{name}: envelope outside registered grid')
        sl=np.s_[z//4:Z//4,x//4:X//4]
        land=np.isin(m[sl],LAND)
        outside=int((land&~registered[sl]).sum())
        footprint=np.zeros(m.shape,bool);footprint[sl]=land
        halo=maximum_filter(footprint,size=buffer_px//2+1,mode='constant',cval=0)
        out_margin=halo&~registered&~footprint
        zz,xx=np.where(out_margin)
        margin_count=int(out_margin.sum())
        rows.append({'name':name,'envelope':[x,z,X,Z],'land_samples':int(land.sum()),'outside_interior_ocean_samples':outside,'passes_boundary_gate':outside==0 and bool(land.any()),'buffer_px':buffer_px,'buffer_samples_outside_interior':margin_count,'sample_buffer_conflicts':[[int(a*4),int(b*4)] for a,b in zip(xx[:16],zz[:16])],'passes_buffer_gate':margin_count==0})
    return rows


def require_interior_placement(t, report, root=ROOT):
    """Mandatory pre-write gate for new expanded terrain and chart generation."""
    v,k,*_=tla_decode(root); known=np.repeat(np.repeat(k,8,0),8,1)
    registered=interior_basin(v,known,tuple(p+OFFSET for p in ANCHOR))[OFFSET//4:,OFFSET//4:]
    m=extended_raster(t)
    rows=check_regions(m,registered,{r['name']:r['envelope'] for r in report['regions']})
    rejected=[r['name'] for r in rows if not (r['passes_boundary_gate'] and r['passes_buffer_gate'])]
    if rejected:
        raise ValueError('Gaia Falls interior-ocean gate rejected: '+', '.join(rejected))
    return rows


def audit():
    v,k,*_=tla_decode(); known=np.repeat(np.repeat(k,8,0),8,1)
    basin=interior_basin(v,known,tuple(p+OFFSET for p in ANCHOR))
    registered=basin[OFFSET//4:,OFFSET//4:]
    t=ExtendedTerrain(block_rows=656); m=extended_raster(t)
    rows=check_regions(m,registered,REGIONS)
    # Only existing candidate water AND TLA strict water inside the connected
    # eastern sea are eligible; no overwriting any established or authored land.
    safe=registered & np.isin(v[1024:,1024:],(1,2,3,4)) & np.isin(m,(1,2,3,4))
    allowed=safe.reshape(384,8,384,8).all((1,3))
    opts=[placement_options(allowed,w,h) for w,h in [(2304,2560),(2048,2048),(1792,2048),(1536,1792),(1280,1536),(1024,1280)]]
    return {'offset':OFFSET,'anchor':ANCHOR,'clearance_samples':5,'regions':rows,'relocation_options':opts,'warning':'Default registered collision only. Connected eastern sea is a conservative boundary gate, not exact graphical Gaia Falls tracing. No relocation authorized or implemented. Existing runtime sailing bounds remain unchanged.'},v,known,basin


def render(report,v,known,basin,path):
    p=np.full((*v.shape,3),(46,47,53),np.uint8)
    water=known&np.isin(v,(1,2,3,4,6));p[water]=(74,90,113);p[basin]=(37,100,145);p[known&np.isin(v,LAND)]=(111,151,99)
    m=extended_raster(ExtendedTerrain(block_rows=656))
    for r in report['regions']:
        x,z,X,Z=r['envelope'];sl=np.s_[z//4:Z//4,x//4:X//4]; mask=np.isin(m[sl],LAND)
        target=p[(z+OFFSET)//4:(Z+OFFSET)//4,(x+OFFSET)//4:(X+OFFSET)//4]
        target[mask]=(97,202,165) if r['passes_boundary_gate'] else (217,90,90)
    im=Image.new('RGB',(1120,1220),'#19232c');im.paste(Image.fromarray(p).resize((1024,1024),Image.Resampling.NEAREST),(48,68));d=ImageDraw.Draw(im)
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16);bf=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',24)
    d.text((48,20),'ASHFALL | Gaia Falls interior-ocean boundary audit',font=bf,fill='white')
    def xy(x,z):return (48+(x+OFFSET)/16,68+(z+OFFSET)/16)
    for r in report['regions']:
        x,z,X,Z=r['envelope'];color='#83e5c4' if r['passes_boundary_gate'] else '#ff746e';d.rectangle((*xy(x,z),*xy(X,Z)),outline=color,width=3);d.text(xy(x,z-330),r['name']+(' — margin review' if r['passes_boundary_gate'] and not r['passes_buffer_gate'] else ' — interior' if r['passes_boundary_gate'] else ' — rejected'),font=f,fill=color,stroke_width=2,stroke_fill='#19232c')
    a,b=xy(*ANCHOR);d.ellipse((a-5,b-5,a+5,b+5),fill='#f8db88');d.text((a+8,b-15),'Interior anchor',font=f,fill='white',stroke_width=2,stroke_fill='#19232c')
    for i,(color,s) in enumerate([((37,100,145),'Connected eastern sea'),((74,90,113),'Other water / not authorized'),((111,151,99),'Native land / enclosing terrain'),((46,47,53),'Unknown / excluded')]):
        x=48+(i%2)*520;y=1106+(i//2)*25;d.rectangle((x,y,x+16,y+16),fill=color);d.text((x+23,y),s,font=f,fill='white')
    for i,(color,s) in enumerate([((97,202,165),'Varethia authored land'),((217,90,90),'Rejected Namaris authored land')]):
        x=48+i*520;y=1156;d.rectangle((x,y,x+16,y+16),fill=color);d.text((x+23,y),s,font=f,fill='white')
    d.text((48,1190),'Native TLA collision grid; not a gameplay screenshot or exact waterfall-art map.',font=f,fill='white');im.save(path)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True);parser.add_argument('--enforce',action='store_true');args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    r,v,k,b=audit();(args.out/'gaia-boundary.json').write_text(json.dumps(r,indent=2)+'\n');render(r,v,k,b,args.out/'gaia-boundary.png');print(json.dumps(r,indent=2))
    if args.enforce and not all(x['passes_boundary_gate'] and x['passes_buffer_gate'] for x in r['regions']):raise SystemExit(1)
