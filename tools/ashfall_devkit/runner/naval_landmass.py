#!/usr/bin/env python3
"""Read-only world-map island siting survey, 4px collision resolution.
Requires numpy, scipy, Pillow. Does not edit terrain or imply native acceptance.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.ndimage import distance_transform_edt, label, minimum_filter
from PIL import Image, ImageDraw, ImageFont
from naval_terrain import Terrain, WORLD_SIZE


def raster(t):
    tiles = np.asarray(t.tiles, dtype=np.uint8)
    meta = np.asarray(t.metatiles, dtype=np.int32)
    # Each metatile consists of 2x2 collision tiles (4x4 samples each).
    lookup = [tiles[meta + layer*256].reshape(-1,2,2,4,4).transpose(0,1,3,2,4).reshape(-1,8,8)
              for layer in range(2)]
    out = []
    for layer in range(2):
        plane=np.empty((2048,2048),dtype=np.uint8)
        for q in range(256):
            b=t.overrides.get(q,q)+layer*320
            row,col=divmod(b,32)
            ids=np.array([[int(v,16)&0xffff for v in r[col*16:col*16+16]] for r in t.blocks[row*16:row*16+16]])
            qz,qx=divmod(q,16)
            plane[qz*128:(qz+1)*128,qx*128:(qx+1)*128]=lookup[layer][ids].transpose(0,2,1,3).reshape(128,128)
        out.append(plane)
    return np.where(out[1],out[1],np.where(out[0],out[0],7))


def survey(t):
    data=raster(t)
    # Strict open water: 1..4 only; shallow value 6 is walkable too.
    sea=(data>=1)&(data<=4)
    clearance=distance_transform_edt(sea)*4
    # 8px square hull clearance on the 4px lattice.
    navigable=sea|(data==6)
    labels,n=label(minimum_filter(navigable,size=5,mode="constant",cval=0))
    dock=labels[2222//4,5376//4]
    counts=np.bincount(labels.ravel()); counts[0]=0
    ocean=int(counts.argmax())
    # Find potential mainland departures on the actual main ocean component.
    # Candidate check is a conservative host-only 24px dock pair.
    departures=[]
    for z in range(1600,4160,8):
        for x in range(4000,7552,8):
            if labels[z//4,x//4]!=ocean or clearance[z//4,x//4]>40: continue
            for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
                if t.dock(x,z,dx,dz):
                    departures.append((x,z,dx,dz))
    departures.sort(key=lambda c:(c[0]-5376)**2+(c[1]-2222)**2)
    docks=[]
    for x,z,dx,dz in departures:
        if all((x-d["water"][0])**2+(z-d["water"][1])**2>=256**2 for d in docks):
            docks.append(dict(water=[x,z],land=[x+24*dx,z+24*dz]))
        if len(docks)==4: break
    anchor=docks[0]["water"] if docks else [5376,2222]
    # Candidate centers in the largest default-map ocean component.
    # 192px core + 64px surrounding buffer (320px square; corner distance <227px).
    # exclude world edges and current east-Kalay test area; no claim about story routes.
    candidates=[]
    for z in range(384,WORLD_SIZE-384,32):
        for x in range(384,WORLD_SIZE-384,32):
            d=float(clearance[z//4,x//4])
            if labels[z//4,x//4]==ocean and d>=228 and 384**2 <= (x-anchor[0])**2+(z-anchor[1])**2 <= 1800**2:
                candidates.append((x,z,d))
    # Favor nearby locations, but keep proposals separate; this is only a survey.
    candidates.sort(key=lambda c:(c[0]-anchor[0])**2+(c[1]-anchor[1])**2)
    chosen=[]
    for x,z,d in candidates:
        if all((x-a['x'])**2+(z-a['z'])**2>=512**2 for a in chosen):
            chosen.append(dict(x=x,z=z,clearance=round(d,1),quarter=[x//512,z//512],footprint=192,buffer=64))
        if len(chosen)==6: break
    return data,sea,clearance,chosen,dict(samples=int(data.size),strict_water_samples=int(sea.sum()),
        pilot_component=int(dock),pilot_component_samples=int((labels==dock).sum()) if dock else 0,
        main_ocean_component=ocean, main_ocean_samples=int(counts[ocean]),
        candidate_departures=docks, candidate_grid_points=len(candidates),candidates=chosen,
        caveats=['default world map only; permits shallow water for connectivity but excludes it from island footprint', 'not a native sailing route or story/graphics audit','distance is Euclidean to nearest non-strict-water sample; conservative 228px threshold for a 320px square, not a proof of dock or safe route after construction'])


def render(data,chosen,docks,out):
    # Source collision map, not an in-game screenshot or newly authored island.
    colors=np.array([(45,49,58),(23,63,100),(30,79,118),(39,95,133),(55,112,149),(109,155,97),(105,175,177),(106,146,91),(138,159,97),(70,111,76),(140,145,111),(160,147,111),(175,164,132),(60,60,66),(60,60,66),(60,60,66)],dtype=np.uint8)
    img=Image.fromarray(colors[data]).resize((1024,1024),Image.Resampling.NEAREST)
    canvas=Image.new('RGB',(1088,1150),(245,246,247)); canvas.paste(img,(32,58)); d=ImageDraw.Draw(canvas)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
    bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
    d.text((32,14),'ASHFALL | World-map landmass survey',font=bold,fill=(24,32,41))
    for i in range(17):
        k=32+i*64; j=58+i*64
        d.line((k,58,k,1082),fill=(83,113,130),width=1); d.line((32,j,1056,j),fill=(83,113,130),width=1)
    def p(x,z): return 32+x/8,58+z/8
    for i,c in enumerate(chosen,1):
        x,z=p(c['x'],c['z']); d.rectangle((x-20,z-20,x+20,z+20),outline=(255,210,90),width=2)
        d.ellipse((x-9,z-9,x+9,z+9),fill=(255,210,90),outline=(28,38,47)); d.text((x+12,z-9),str(i),font=font,fill=(255,245,210),stroke_width=1,stroke_fill=(25,35,45))
    x,z=p(5376,2222);d.ellipse((x-5,z-5,x+5,z+5),fill=(255,255,255),outline=(25,35,45));d.text((x+8,z+8),'Pilot dock',font=font,fill='white',stroke_width=1,stroke_fill=(25,35,45))
    for i,c in enumerate(docks,1):
        x,z=p(*c['water']); d.rectangle((x-4,z-4,x+4,z+4),fill=(255,119,100),outline=(25,35,45));d.text((x+7,z-12),'D'+str(i),font=font,fill='white',stroke_width=1,stroke_fill=(25,35,45))
    d.text((32,1096),'Blue: strict water   Green: walkable land   Cyan: shallow overlap   Gold: islands   Red: docks',font=font,fill=(24,32,41))
    d.text((32,1120),'Default collision data; not a game screenshot. No islands have been added.',font=font,fill=(24,32,41))
    canvas.save(out)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    t=Terrain();data,sea,clearance,chosen,report=survey(t)
    # Deterministic independent point checks against scalar decoder.
    rng=np.random.default_rng(409); coords=rng.integers(0,WORLD_SIZE,size=(4096,2))
    for x,z in coords:
        assert data[z//4,x//4]==t.collision(int(x),int(z)), (x,z)
    report['scalar_cross_checks']=len(coords)
    (a.out/'survey.json').write_text(json.dumps(report,indent=2)+'\n');render(data,chosen,report['candidate_departures'],a.out/'landmass-survey.png');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
