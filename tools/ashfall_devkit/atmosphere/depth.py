"""Map-local, floor-projected optical light shafts (no shared renderer writes).
Compile a source-anchored graduated shaft into unused native tile/palette slots,
with Statepack verified state strips. Runtime activation belongs to the scene.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageChops
from atmosphereforge import m, require
import statepack

REF = 'fab_observatory_desert_hall'
# Existing east wall aperture occupies map cells (39..41, 3..4).
# The ground projection begins immediately beneath it; stops before the lens ring.
APERTURE = (648, 80)
BANKS = (7, 8, 9)


def level(x, z):
    t = z - APERTURE[1]
    if not 0 <= t < 48:
        return 0
    # Oblique, widening light with a soft edge and declining energy.
    center = APERTURE[0] - t * 0.15
    width = 10 + t * 0.42
    radial = min(1, max(0, (width - abs(x - center)) / (width * 0.6)))
    envelope = min(1, (48 - t) / 18)
    return min(3, max(0, int(4.0 * radial * envelope)))


def grade(rgb, amount):
    # Native RGB555; tint towards warm ivory, preserving stone luminance and texture.
    return tuple(min(248, c + amount * delta) for c, delta in zip(rgb, (16, 16, 16)))


def author(out):
    s = m.Source.get(REF)
    d = copy.deepcopy(s.d)
    src = m.ROOT / m.MAPDIR / REF
    require((s.W,s.H,s.offs)==(48,32,[(0,0),(48,0),(0,32)]),'unexpected hall layout')
    require(d['header'][7:10]==[1,1,1] and not d['animationInventory']['destinationTiles'],'unexpected tileset layout/animation')
    require(not d['issues'] and d['blendText'] in (None,'end','end\n'),'unresolved dependencies or blending')
    require([s.cell(0,x,4)[0]&4095 for x in range(39,42)]==[110,111,112],'aperture source changed')
    mt=d['mt']; original_mt=len(mt); start=1+max(w&1023 for r in mt for w in r)
    require(not set(BANKS)&{w>>12 for r in mt for w in r},'palette bank already referenced')
    original_palette=copy.deepcopy(d['palette'])
    for i,bank in enumerate(BANKS):
        require(all(c==(0,0,0) for c in d['palette'][bank*16:(bank+1)*16]),'palette bank not empty')
        for c in range(1,8):
            d['palette'][16*bank+c]=grade(original_palette[32+c],i)
            d['palette'][16*bank+7+c]=grade(original_palette[32+c],i+1)
    base=[[tuple(s.cell(l,x,y)) for y in range(s.H) for x in range(s.W)] for l in range(3)]
    lit=[r[:] for r in base]; cache={}; next_tile=start; changed=set(); intensity={}
    for z in range(5,8):
        for x in range(36,45):
            old=base[0][z*s.W+x]; words=list(mt[old[0]&4095]); new=words[:]
            for k,w in enumerate(words):
                gx=x*16+(k%2)*8; gz=z*16+(k//2)*8
                levels=[level(gx+i%8,gz+i//8) for i in range(64)]
                if not max(levels): continue
                require(old[1:]==(0,0) and all(s.cell(l,x,z)[0]==0 for l in (1,2)),'shaft intersects non-floor or foreground')
                require(w>>12==2,'shaft intersects non-stone source')
                pix=m.viewer.tile_pixels(d['art'],512+(w&1023),w)
                require(all(1<=v<=7 for v in pix),'shaft source palette changed')
                # Choose a two-grade bank per native tile. Clamp only upwards to
                # its upper grade, never brighten outside the projected mask.
                lo=min(2,min(levels)); bank=BANKS[lo]
                vals=tuple(v+7*(a>lo) for v,a in zip(pix,levels))
                key=vals
                if key not in cache:
                    require(next_tile<1024,'native tile capacity exhausted')
                    block,t=divmod(512+next_tile,512); width,data=d['art'][block-1]; sx=t%(width//8)*8; sy=t//(width//8)*8
                    for yy in range(8):data[(sy+yy)*width+sx:(sy+yy)*width+sx+8]=vals[yy*8:yy*8+8]
                    cache[key]=next_tile; next_tile+=1
                new[k]=(bank<<12)|cache[key]
                for i,(v,a) in enumerate(zip(pix,vals)):
                    rgb=d['palette'][bank*16+a]
                    if rgb!=original_palette[32+v]:
                        p=(gx+i%8,gz+i//8);changed.add(p);intensity[p]=lo+(a>7)
                        require(level(*p)>0,'projection leaked')
            if new!=words:
                if new not in mt:mt.append(new)
                lit[0][z*s.W+x]=((old[0]&0xf000)|mt.index(new),*old[1:])
    require(changed and len(mt)<4096,'empty shaft or metatile capacity')
    spare,strips=statepack.pack([base,lit],s.W,s.H)
    # Reserve donor row 3 and following; existing lens/pulse rows 0..2 untouched.
    spare={(x,y+3):v for (x,y),v in spare.items()}; strips=[[(sx,sy+3,w,dx,dy) for sx,sy,w,dx,dy in group] for group in strips]
    require(not statepack.verify([base,lit],spare,strips,s.W,s.H),'statepack replay mismatch')
    lines=(src/'map.txt').read_text().splitlines(); rows=[r.split() for r in lines[1:]]
    for (x,y),v in spare.items():
        require(rows[y][x]=='0:ff:0','donor cell occupied');rows[y][x]=m.hexcell(v)
    require(all(a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000 for la,lb in zip(base,lit) for a,b in zip(la,lb)),'metadata altered')
    p=m.project(); before,missing=p.render(s.row);require(not missing,'base render unresolved')
    preview=copy.deepcopy(d)
    for z in range(s.H):
        for x in range(s.W):preview['cells'][z*128+x]=lit[0][z*s.W+x]
    after,missing,_=p.render_detailed(s.row,scene_data=preview);require(not missing,'candidate render unresolved')
    diff=ImageChops.difference(before.convert('RGB'),after.convert('RGB')); bbox=diff.getbbox(); require(bbox,'no visible projection')
    actual={(x,z) for z in range(bbox[1],bbox[3]) for x in range(bbox[0],bbox[2]) if diff.getpixel((x,z))!=(0,0,0)}
    require(actual==changed,'visible mask disagrees with authoring')
    # Unpowered render must be exact despite new palettes and tile assets.
    off,missing,_=p.render_detailed(s.row,scene_data=d);require(not missing and off.tobytes()==before.tobytes(),'unpowered scene changed')
    out.mkdir(parents=True,exist_ok=False)
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (out/'metatiles.tsv').write_text(m.table_text((src/'metatiles.tsv').read_text().splitlines()[0],mt,True))
    palette=Image.open(src/'palette.png').copy();palette.putpalette([v for c in d['palette'] for v in c]+[0]*96);palette.save(out/'palette.png')
    for i,(_,data) in enumerate(d['art']):
        name=f'tiles_{"abc"[i]}.png'
        if data==s.d['art'][i][1]:continue
        sheet=Image.open(src/name).copy();sheet.putdata(data);sheet.save(out/name)
    (out/'observatory_shaft.inc').write_text('/* Atmosphereforge depth / Statepack: east aperture ground projection. */\nstatic void Observatory_LightShaft(void) {\n'+''.join(f'  MapGrid_CopyCells({sx},{sy},{w},1,{dx},{dy});\n' for sx,sy,w,dx,dy in strips[0])+'}\n')
    before.crop((560,32,736,208)).resize((352,352),Image.Resampling.NEAREST).save(out/'before.png')
    after.crop((560,32,736,208)).resize((352,352),Image.Resampling.NEAREST).save(out/'after.png')
    receipt=dict(status='static_pass',map_row=s.row,source='east wall aperture',anchor=APERTURE,changed_pixels=len(actual),bbox=bbox,levels={str(i):sum(a==i for a in intensity.values()) for i in (1,2,3)},new_tiles=next_tile-start,new_metatiles=len(mt)-original_mt,banks=BANKS,strips=strips[0],unpowered_exact=True,metadata_invariant=True,additional_actors=0,additional_blend_layers=0,source_hashes={n:hashlib.sha256((src/n).read_bytes()).hexdigest() for n in ('map.txt','metatiles.tsv','tiles_a.png','tiles_b.png','palette.png')})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt


def main(argv):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',required=True,type=Path);args=parser.parse_args(argv);print(json.dumps(author(args.out),indent=2));return 0
