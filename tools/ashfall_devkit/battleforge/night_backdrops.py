#!/usr/bin/env python3
"""Author palette-only night variants of the original 7-bit TBS battle art.
No bitmap or resource IDs are duplicated. The preview is source art, not mGBA.
"""
from pathlib import Path
import argparse
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[3]
ART = ROOT / 'games/tbs/src/graphics/battle_bg'
TABLE = ROOT / 'games/tbs/src/battle/battle/night_backdrop_palettes.inc'
# Independent colour grading for each biome: RGB multipliers and blue lift.
# Retain highlights and hue distinctions rather than tinting every pixel alike.
BIOMES = {
    'grassland': ((0.30, 0.39, 0.53), 3, 'Grassland'),
    'forest': ((0.36, 0.48, 0.63), 3, 'Woodland'),
    'desert': ((0.30, 0.38, 0.55), 4, 'Desert'),
    'beach': ((0.30, 0.40, 0.56), 3, 'Coast'),
    'snowfield': ((0.34, 0.42, 0.60), 3, 'Snowfield'),
    'kolima_forest': ((0.35, 0.47, 0.62), 3, 'Kolima Forest'),
    'mogall_forest': ((0.34, 0.45, 0.62), 3, 'Mogall Forest'),
    'lamakan_desert': ((0.31, 0.39, 0.56), 4, 'Lamakan Desert'),
    'suhalla_desert': ((0.30, 0.38, 0.55), 4, 'Suhalla Desert'),
    'suhalla_gate': ((0.34, 0.42, 0.58), 3, 'Suhalla Gate'),
    'tret_tree_branch': ((0.34, 0.45, 0.60), 3, 'Tret branches'),
    'pirate_ship': ((0.34, 0.43, 0.60), 3, 'Pirate ship'),
    'colosso': ((0.34, 0.42, 0.58), 3, 'Colosso'),
    'babi_lighthouse': ((0.34, 0.42, 0.58), 3, 'Babi Lighthouse exterior'),
    'tolbi_ship_deck': ((0.34, 0.43, 0.60), 3, 'Ship deck'),
}

PROTECTED = {'aerial_view': 'summon', 'nereth_trench': 'enclosed mine, no daylight in Nereth', 'aja_backdrop': 'character arena', 'altin_peak': 'enclosed mine', 'altmiller_cave': 'enclosed cave', 'another_vale': 'scripted prologue', 'crossbone_isle_cave': 'enclosed cave', 'dusk_clouds': 'summon', 'goma_cave': 'enclosed cave', 'heart_floor': 'character arena', 'imil_fuchin_falls': 'cave backdrop', 'interior': 'enclosed room', 'mercury_lighthouse': 'enclosed lighthouse', 'mercury_lighthouse_aerie': 'scripted lighthouse arena', 'mystery_citadel': 'character arena', 'nereth_ground': 'world without daylight', 'nereth_deck': 'world without daylight', 'nereth_salt': 'enclosed mine', 'nereth_drill': 'enclosed lockworks', 'nereth_sea_cave': 'enclosed cave', 'nereth_shore': 'no sun: always night', 'sol_sanctum': 'enclosed sanctum', 'tolbi_ship_interiors': 'enclosed ship', 'tret_tree_interiors': 'enclosed tree', 'tunnel_ruins': 'enclosed ruins', 'umbral_rift': 'fixed otherworld', 'umbral_throne': 'fixed otherworld', 'vale_storm': 'scripted storm', 'venus_lighthouse': 'enclosed lighthouse', 'venus_lighthouse_aerie': 'scripted lighthouse arena', 'venus_lighthouse_aerie_storm': 'scripted storm', 'violet_sky': 'summon'}

def palette_for(name):
    if name == "grassland":
        from grassland_sky import endpoints
        return endpoints()[1]
    factors, lift, _ = BIOMES[name]
    with Image.open(ART / (name+'.png')) as im:
        assert im.mode == 'P' and im.size == (256,120)
        assert len(im.getpalette()) == 384 and max(im.getdata()) < 128
        p = im.getpalette()
    result=[]
    for i in range(0,len(p),3):
        rgb=[v>>3 for v in p[i:i+3]]
        if max(rgb)==0: result.append(0); continue
        # Add cool ambient light in proportion to original brightness, so
        # deep shadows remain deep. Output is exactly representable RGB555.
        r,g,b=[min(31,max(0,round(v*f))) for v,f in zip(rgb,factors)]
        b=min(31,b+round(lift*max(rgb)/31))
        result.append(r|(g<<5)|(b<<10))
    return result

# Restrict the sky grade to entries overwhelmingly used in the upper sky.
# Forest has no visible horizon; use amber light on the existing canopy.
SKY_BANDS = {'grassland': 32, 'desert': 43, 'beach': 45, 'snowfield': 33, 'lamakan_desert': 43, 'suhalla_desert': 43, 'suhalla_gate': 32, 'tolbi_ship_deck': 36, 'pirate_ship': 36, 'colosso': 32, 'babi_lighthouse': 32}

def sunset_palette_for(name):
    if name == "grassland":
        from grassland_sky import endpoints
        return endpoints()[0]
    with Image.open(ART / (name+'.png')) as im:
        pixels=list(im.getdata()); p=im.getpalette()
    sky_height=SKY_BANDS.get(name,0)
    total=[0]*128; sky=[0]*128; height_sum=[0]*128
    for pos,index in enumerate(pixels):
        y=pos//256; total[index]+=1
        if y<sky_height:
            sky[index]+=1; height_sum[index]+=y
    result=[]
    for i in range(128):
        r,g,b=(v>>3 for v in p[3*i:3*i+3]); lum=(2*r+4*g+b+3)//7
        if max(r,g,b)==0:
            result.append(0); continue
        # Colours used almost exclusively in the open sky get a rose-violet
        # zenith and amber horizon; shared terrain indices retain land grade.
        land=(min(31,(13*r+4*lum+8)>>4), (11*g+lum+8)>>4, (9*b+2*lum+8)>>4)
        if sky[i] and b>=g and b>=r:
            t=min(1.,height_sum[i]/sky[i]/max(1,sky_height-1))
            horizon=tuple(a+(z-a)*t for a,z in zip((14,8,21),(31,20,10)))
            # Fade the grade on shared indices rather than introducing a hard
            # band where a colour is also present on a distant mountain.
            weight=max(0.,min(1.,(sky[i]/total[i]-.35)/.50))
            c=tuple(round(a+(z-a)*weight) for a,z in zip(land,horizon))
        else:
            c=land
        result.append(c[0]|(c[1]<<5)|(c[2]<<10))
    return result

def table_text():
    out=['/* Generated by tools/ashfall_devkit/battleforge/night_backdrops.py. */']
    for name in BIOMES:

        for prefix, p in [('Night',palette_for(name)),('Sunset',sunset_palette_for(name))]:
            out.append('static const u16 '+prefix+'Palette_'+name+'[128] = {')
            out.extend('  '+', '.join('0x%04x'%v for v in p[i:i+8])+',' for i in range(0,128,8))
            out.append('};')
    return '\n'.join(out)+'\n'

def graded_image(name, p):
    with Image.open(ART/(name+'.png')) as src: im=src.copy()
    rgb=[]
    for c in p:
        rgb.extend(round(((c>>s)&31)*255/31) for s in (0,5,10))
    im.putpalette(rgb)
    return im

def night_image(name):
    return graded_image(name, palette_for(name))

def sunset_image(name):
    return graded_image(name, sunset_palette_for(name))

def preview(path):
    # Full geometry of each original bitmap; labels make the comparisons clear.
    panel=Image.new('RGB',(1600,len(BIOMES)*272+100),'#19212c')
    draw=ImageDraw.Draw(panel)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    title=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',25)
    draw.text((20,13),'ASHFALL  /  BATTLE LIGHTING',font=title,fill='#f2e9d8')
    draw.text((20,58),'DAY',font=font,fill='#e8e8e8')
    draw.text((544,58),'SUNSET',font=font,fill='#f2bd8e')
    draw.text((1068,58),'NIGHT',font=font,fill='#b9cdf3')
    for row,(name,(_,_,label)) in enumerate(BIOMES.items()):
        y=90+row*272
        draw.text((20,y),label,font=font,fill='#e8e8e8')
        with Image.open(ART/(name+'.png')) as im:
            panel.paste(im.convert('RGB').resize((512,240),Image.Resampling.NEAREST),(20,y+26))
        panel.paste(sunset_image(name).convert('RGB').resize((512,240),Image.Resampling.NEAREST),(544,y+26))
        panel.paste(night_image(name).convert('RGB').resize((512,240),Image.Resampling.NEAREST),(1068,y+26))
    panel.save(path)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');parser.add_argument('--preview',type=Path);args=parser.parse_args()
    text=table_text()
    if args.check:
        if TABLE.read_text()!=text: raise SystemExit('Night palette table out of date')
    else: TABLE.write_text(text)
    if args.preview: preview(args.preview)
