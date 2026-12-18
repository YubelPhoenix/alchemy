#!/usr/bin/env python3
"""Ankohl ladder variant plus independent, tile-encoded Suhalla vista candidate.

The native mountain silhouette is harvested from Ankohl's scenic plane. Its
forest is not reused: the basin uses authored arid ridges and sand. Art only;
never register as a scene until TBS collision and save migration are verified.
"""
import argparse
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw
from composite import Composite
from observatory_ankohl import extract, LADDER_RECT
from observatory_desert import donor
import tla_moonlight as t

W,H=480,384


def native_scenery():
    d=donor()
    im=Image.new('RGB',(W,112))
    for y in range(7):
        for x in range(30):
            for i,word in enumerate(t.metatile(d,2,x,y)):
                idx=d['header'][9]*512+(word&1023)
                if not 512<=idx<2048 or word>>12>=14:
                    raise ValueError(f'Unsupported scenic tile {word:#x}')
                pixels=t.viewer.tile_pixels(d['art'],idx,word)
                tile=Image.new('RGB',(8,8))
                tile.putdata([d['palette'][(word>>12)*16+c] for c in pixels])
                im.paste(tile,(16*x+8*(i%2),16*y+8*(i//2)))
    return im


def rgb5(rgb):
    return tuple(max(0,min(248,round(v/8)*8)) for v in rgb)


def landscape():
    source=native_scenery()
    out=Image.new('RGB',(W,H)); p=out.load(); src=source.load()
    # Suhalla is an enclosed sandy basin: cool, hazy distant peaks; warm foothills;
    # no sea, forest, structures or walkable ground in the panorama.
    for y in range(104):
        for x in range(W):
            r,g,b=src[x%464,y]
            if y<40 and b>r+12:
                p[x,y]=rgb5((r*.76+64,g*.79+47,b*.84+30))
            else:
                v=.27*r+.55*g+.18*b
                if g>r+12 and g>b+8:
                    p[x,y]=rgb5((v*.85+63,v*.83+44,v*.77+27))
                else:
                    p[x,y]=rgb5((r*.76+53,g*.73+52,b*.65+56))
    # The basin itself has a broad shallow depth gradient and irregular,
    # staggered crescent dunes. Reuse 8x8 sand texture, as a native tile artist
    # would; no stretched aerial map, no forest pixels and no ocean.
    for y in range(96,H):
        for x in range(W):
            # Keep the actual hill silhouette where it projects below the horizon.
            if y<104 and y < 97+2*math.sin(x/22)+2*math.sin(x/8):
                continue
            warm=min(4,(y-96)//64)
            p[x,y]=(208+8*(warm//2),184+8*(warm//3),144-8*(warm//2))
    draw=ImageDraw.Draw(out)
    # (centre x, baseline y, width, relief, orientation), arranged in staggered
    # rows and given irregular spacing; the near slopes are broader and darker.
    dunes=[(25,112,54,4,1),(102,110,65,5,-1),(190,116,76,6,1),(290,111,62,4,-1),(409,116,82,6,1),
           (53,134,92,9,-1),(158,139,112,10,1),(282,132,90,8,-1),(405,144,122,10,1),
           (10,165,118,13,1),(139,177,142,14,-1),(310,164,126,12,1),(466,180,118,15,-1),
           (70,211,162,20,1),(266,223,174,22,-1),(446,205,158,19,1),
           (-5,267,186,29,-1),(212,280,218,32,1),(441,259,178,28,-1),
           (80,347,258,41,-1),(371,330,240,38,1),(519,391,254,45,-1)]
    for cx,base,width,relief,orientation in dunes:
        left=cx-width//2; right=cx+width//2
        # A long asymmetrical bright windward face meets a shorter shaded slip
        # face. Crescent tips fall naturally to the sand rather than forming
        # horizontal stripes across the full image.
        pts=[]; foot=[]; back=[]
        for x in range(left,right+1,2):
            u=(x-left)/width
            shape=math.sin(math.pi*u)**1.45
            skew=(.8+.35*(u if orientation==1 else 1-u))
            crest=base-relief*shape*skew
            pts.append((x,round(crest)))
            foot.append((x,round(base+relief*.10*shape)))
            back.append((x,round(base+relief*.28*shape)))
        warm=min(4,max(0,(base-96)//64)); sand=(208+8*(warm//2),184+8*(warm//3),144-8*(warm//2))
        lit=tuple(min(248,c+8) for c in sand)
        mid=tuple(max(0,c-8) for c in sand)
        shade=tuple(max(0,c-(8 if base<160 else 16)) for c in sand)
        draw.polygon(pts+back[::-1],fill=shade)
        # Lit crest and broad face; the far edge stays soft and unobtrusive.
        upper=[(x,round(y-relief*.34*math.sin(math.pi*(x-left)/width))) for x,y in pts]
        draw.polygon(upper+foot[::-1],fill=lit)
        draw.polygon(pts+foot[::-1],fill=mid)
        draw.line(upper,fill=lit,width=1)
    # Give the arid terrain the restrained pixel texture of a genuine Suhalla
    # sand tile. Snap the distant dune contours to 2px before texturing, so
    # equivalent silhouettes can share tiles and leave VRAM for ladders/props.
    import mapfab
    from gaol_native_masonry import paint
    sd=mapfab.project().load(0x98)
    ox,oy=[v//2 for v in sd['layers'][0][:2]]
    sample=paint(sd,0,sd['mt'][sd['cells'][(oy+1)*128+ox+1][0]&4095]).convert('RGB').crop((0,0,8,8))
    brightness=[sum(c) for c in sample.getdata()]; median=sorted(brightness)[31]
    texture=[-8 if v<median else 0 for v in brightness]
    dune=out.crop((0,112,W,H)).resize((W//2,(H-112)//2),Image.Resampling.NEAREST).resize((W,H-112),Image.Resampling.NEAREST)
    out.paste(dune,(0,112));p=out.load()
    for y in range(112,H):
        for x in range(W):
            c=p[x,y];shade=texture[(y%8)*8+x%8]
            p[x,y]=tuple(max(0,v+shade) for v in c)
    return out


def encode_vista(im,comp):
    """Append opaque 4bpp tiles with band-local palettes; tower indices stay fixed."""
    words=[]; actual=Image.new('RGB',im.size)
    for band_y in range(0,H,48):
        band=im.crop((0,band_y,W,band_y+48))
        q=band.quantize(colors=15,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
        raw=q.getpalette()
        cols=[rgb5(tuple(raw[i:i+3])) for i in range(0,min(45,len(raw)),3)]
        pal=[(0,0,0)]+cols+[(0,0,0)]*(15-len(cols))
        pi=len(comp.rows); comp.rows.append(pal)
        for yy in range(0,48,8):
            row=[]
            for xx in range(0,W,8):
                pix=tuple(1+v for v in q.crop((xx,yy,xx+8,yy+8)).getdata())
                # Use native H/V flip flags when a tile already exists mirrored.
                variants=(pix,tuple(pix[8*j+7-i] for j in range(8) for i in range(8)),
                          tuple(pix[8*(7-j)+i] for j in range(8) for i in range(8)),
                          tuple(pix[8*(7-j)+7-i] for j in range(8) for i in range(8)))
                for flip,candidate in enumerate(variants):
                    if candidate in comp.tile_index:
                        idx=comp.tile_index[candidate];break
                else:
                    flip=0;idx=comp._tile(pix)
                row.append(pi<<12|flip<<10|idx)
                tile=Image.new('RGB',(8,8));tile.putdata([pal[v] for v in pix]);actual.paste(tile,(xx,band_y+yy))
            words.append(row)
    return words,actual


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    tower=extract(out,LADDER_RECT)
    comp=Composite(out); tower_count=len(comp.tiles)
    words,actual=encode_vista(landscape(),comp)
    assert len(comp.tiles)<=1024 and len(comp.rows)<=14
    comp.write(out)
    actual.save(out/'suhalla-vista.png')
    foreground=Image.open(out/'tower-alpha.png').convert('RGBA')
    preview=actual.convert('RGBA');preview.alpha_composite(foreground)
    preview.convert('RGB').save(out/'summit-layer-preview.png')
    # 16x16 map cells; these are native tile words, not pixels embedded in a PNG.
    metatiles=[[[words[2*y][2*x],words[2*y][2*x+1],words[2*y+1][2*x],words[2*y+1][2*x+1]] for x in range(30)] for y in range(24)]
    data={'tower_source':tower['source'],'tower_rect':tower['rect'],'background_donor':'TLA map_031 layer 2 native mountain skyline; authored dunes; TBS map_148 (scene 0x98) sand texture','background_scroll':[12,12],'background_priority':3,'foreground_priority':[2,2], 'background_metatiles':metatiles,'tower_tiles':tower_count,'combined':comp.report(),'route_contract':{'hall_exit':2,'summit_entrance':1,'summit_return_exit':1,'hall_return_entrance':2,'guardian_return_entrance':2,'requires':'FLAG_OBSERVATORY_ALIGNED','native_climb_verified':False},'registered':False,'remaining':'TBS MB_CLIMB and terrain shape adaptation; gated reciprocal hall/summit transition; guardian and chest anchors; old-save migration; native visual and gameplay review'}
    (out/'vista.json').write_text(json.dumps(data,indent=2)+'\n')
    return data

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
    print(json.dumps(build(a.out)['combined'],indent=2))
