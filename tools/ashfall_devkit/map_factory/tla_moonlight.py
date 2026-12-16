#!/usr/bin/env python3
"""Harvest Garoh's moonlit pond as a three-layer TBS-compatible art prefab.

Uses the original TLA map_055 and its separate metatile plane, not a screenshot.
The preview is a software render, not native playback or a registered village.
The source's pond has its own BG2 reflection; keep the layers separate.
"""
import argparse
import csv
import json
from functools import lru_cache
import re
import sys
from pathlib import Path
from types import SimpleNamespace
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics'))
import viewer
from composite import Composite

TLA = ROOT / 'games/tla/src'
PIN = 'd2b512611d2aeab7a6ab097ba8372799513cb9f7'
MAP = TLA / 'map/map_055'
POND = (9, 7, 5, 5)
# The pinned Garoh routine preserves these nine colors in BG palette 6.
MOON = [(31,31,31),(29,29,30),(27,28,29),(25,27,28),(23,25,27),
        (21,24,26),(15,18,19),(10,12,13),(5,6,6)]


def plane(path):
    lines = path.read_text().splitlines()
    m = re.fullmatch(r'cell:u\d+\tgrid:128x128\tfill:(\w+)\tat:(\d+),(\d+)', lines[0])
    if not m:
        raise ValueError(f'Unsupported grid: {path}')
    fill, x, y = int(m[1], 16), int(m[2]), int(m[3])
    out = [fill] * 16384
    for j, line in enumerate(lines[1:], y):
        row = [int(v, 16) for v in line.split()]
        out[j*128+x:j*128+x+len(row)] = row
    return out


def load(map_id=55):
    map_dir = TLA / f"map/map_{map_id:03d}"
    rows = list(csv.reader((TLA/'field/common/map/layered.tsv').open(), delimiter='\t'))[1:]
    entries = viewer.directory((TLA/'system/resource/directory.s').read_text())
    first = entries.index('Field_Map000')
    row = next([entries[first+int(x,0)] for x in r] for r in rows
               if entries[first+int(r[0],0)] == f'Field_Map{map_id:03d}')
    labels = {}
    for p in (TLA/'graphics/tileset').rglob('*.s'):
        for k, v in re.findall(r'^(\w+):\s*\n\s*\.incbin\s+"([^"\n]+)"', p.read_text(), re.M):
            labels[k] = ROOT / re.sub(r'\.(?:gbapal\.lz|4bpp\.mtf)$','.png',v)
    s = (map_dir/'map.s').read_text()
    hd = [int(x,0) for x in re.search(r'map_header ([^\n]+)',s)[1].split(',')]
    layers = [[int(x,0) for x in v.split(',')] for v in re.findall(r'map_layer ([^\n]+)',s)]
    mt = viewer.table((map_dir/'metatiles.tsv').read_text(),['u16']*4)
    q = plane(map_dir/'grid_metatile.tsv')
    n = 0
    for k,v in enumerate(q):
        if v & 4095 == 4095:
            q[k] = (v & 0xf000) | n
            n += 1
    pal = list(Image.open(labels[row[1]]).convert('RGB').getdata())
    art = []
    for label in row[2:5]:
        with Image.open(labels[label]) as im:
            art.append((im.width, [v&15 for v in im.getdata()]))
    anim = (map_dir/'animation.tsv').read_text()
    dest = set()
    for line in anim.splitlines():
        p = line.split('\t')
        if p[0] == 'frame':
            _, _, count, target, _ = p
            dest.update(range(int(target,0),int(target,0)+int(count,0)))
    return dict(header=hd,layers=layers,mt=mt,cells=q,palette=pal,art=art,
                animText=anim,ramPath=str(labels[row[5]].relative_to(ROOT)),
                animationInventory={'destinationTiles':sorted(dest)})


def night_palette(pal):
    out = []
    for r,g,b in pal:
        lum = (2*(r//8)+4*(g//8)+b//8)*1024//96
        out.append(tuple(min(31,lum*t//1024)*8 for t in (5,6,12)))
    out[97:106] = [tuple(c*8 for c in color) for color in MOON]
    return out


def metatile(d, li, x, y):
    ox,oy=d['layers'][li][:2]
    return tuple(d['mt'][d['cells'][((oy//2+y)%128)*128+(ox//2+x)%128]&4095])


def harvest(d, out):
    """Produce map-local TBS sheets and per-layer metatile rows. No scene IDs."""
    d = dict(d, palette=night_palette(d['palette']))
    src = SimpleNamespace(ref='tla_garoh_pond_night',dir='tla/map_055',d=d)
    comp = Composite()
    # The TBS Source class cannot resolve TLA map rows. Explicitly seed
    # Composite's first-frame cache from the TLA animation sheet.
    comp._frames = {src.ref: first_frames(d)}
    x,y,w,h=POND
    # Retain exactly the original three art planes. Collision/entry behavior is
    # intentionally assigned by the new village map, not copied from Garoh.
    raw = [[[comp.translate(src,li,metatile(d,li,x+xx,y+yy))
             for xx in range(w)] for yy in range(h)] for li in range(3)]
    comp.finalize()
    cells = [[[[comp.final_word(v) for v in row] for row in line]
              for line in layer] for layer in raw]
    out.mkdir(parents=True,exist_ok=True)
    comp.write(out)
    data = dict(source_commit=PIN,source_map='games/tla/src/map/map_055',
                source_rect=list(POND),character_base=1,
                layers=['BG3','BG2','BG1'],priority=d['header'][4:7],
                night_palette_baked=True,metatile_words=cells,
                collision='assign in village; water and rock impassable',
                report=comp.report())
    (out/'pond.json').write_text(json.dumps(data,indent=2)+'\n')
    return data


def first_frames(d):
    """Initial copies from each native animation channel until its first wait."""
    with Image.open(ROOT / d['ramPath']) as im:
        ram=(im.width,[v&15 for v in im.getdata()])
    art=[*d['art'],ram]
    result={}
    active=True
    for line in d['animText'].splitlines():
        op,*f=line.split('\t')
        if op=='channel':
            active=True
        elif op=='frame' and active:
            source,count,dest,wait=map(lambda x:int(x,0),f)
            for k in range(count):
                result[dest+k]=viewer.tile_pixels(art,source+k+512,0)
            if wait:
                active=False
        elif op in ('jump','stop'):
            active=False
    return result


@lru_cache(maxsize=1)
def sine_table():
    data=(ROOT/'games/tbs/src/runtime/trig.s').read_text().split('Trig_SineTable:',1)[1]
    return tuple(int(v) for row in re.findall(r'\.hword\s+([^\n]+)',data)
                 for v in row.split(','))


def native_sin(angle):
    i=((angle+32)&65535)>>6
    q,i=divmod(i,256)
    if i==0: return (0,65536,0,-65536)[q]
    value=sine_table()[256-i if q&1 else i]
    return -value if q>=2 else value


def offsets(y,tick):
    """Same angles and fixed-point LUT as TBS Trig_Sin."""
    a=y*13056+(tick&255)*1024
    b=y*4896-(tick&255)*1024
    return [(3*native_sin(a+i*13056)+7*native_sin(b+i*4896))//8//65536
            for i in range(160)]


def render_layers(d, night, crop=(48,64,288,224)):
    x0,y0,x1,y1=crop
    pal=night_palette(d['palette']) if night else d['palette']
    cache={}
    initial=first_frames(d)
    layers=[]
    for li in range(3):
        im=Image.new('RGBA',(x1-x0,y1-y0))
        base=d['header'][7+li]
        for y in range(y0//16,(y1+15)//16):
            for x in range(x0//16,(x1+15)//16):
                # The daylight routine replaces the 5x5 pond artwork in
                # all three planes with its adjacent authored daytime patch.
                sx=x+11 if not night and 9<=x<14 and 7<=y<12 else x
                for k,e in enumerate(metatile(d,li,sx,y)):
                    absolute=base*512+(e&1023)
                    if not 512<=absolute<2048: continue
                    key=(base,e)
                    if key not in cache:
                        tile=Image.new('RGBA',(8,8))
                        tile.putdata([(*pal[(e>>12)*16+c],255) if c else (0,0,0,0)
                                      for c in viewer.tile_pixels(d['art'],absolute,e,initial)])
                        cache[key]=tile
                    im.paste(cache[key],(x*16+k%2*8-x0,y*16+k//2*8-y0))
        layers.append(im)
    return layers


def frame(layers,tick=None):
    out=Image.new('RGBA',layers[0].size,(0,0,0,255))
    for i in (1,0,2): # Garoh's actual priority order, back to front
        layer=layers[i]
        if i==1 and tick is not None:
            warped=Image.new('RGBA',layer.size)
            for y,dx in enumerate(offsets(64,tick)):
                warped.paste(layer.crop((0,y,layer.width,y+1)),(-dx,y))
            layer=warped
        out.alpha_composite(layer)
    return out.convert('RGB')


def previews(d,out):
    day=frame(render_layers(d,False))
    layers=render_layers(d,True)
    night=frame(layers,12)
    scale=3
    im=Image.new('RGB',(480*scale,160*scale+34),(22,24,30))
    dr=ImageDraw.Draw(im)
    dr.text((12,10),'GAROH SOURCE ART / DAY',fill='white')
    dr.text((240*scale+12,10),'ASHFALL NIGHT PALETTE / RIPPLE PREVIEW',fill='white')
    im.paste(day.resize((240*scale,160*scale),Image.Resampling.NEAREST),(0,34))
    im.paste(night.resize((240*scale,160*scale),Image.Resampling.NEAREST),(240*scale,34))
    im.save(out/'moonlight-preview.png')
    frames=[frame(layers,t).resize((720,480),Image.Resampling.NEAREST) for t in range(0,64,2)]
    frames[0].save(out/'moonlight-ripple.gif',save_all=True,append_images=frames[1:],duration=70,loop=0,disposal=2)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    d=load()
    print(json.dumps(harvest(d,args.out)['report'],indent=2))
    previews(d,args.out)
