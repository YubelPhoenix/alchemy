#!/usr/bin/env python3
"""Detached 33-cell Jezera study; keep the installed 499 geometry and timing.

Use native 64 frontal facial topology and native Mia's profile facial topology.
No runtime sprite, palette table, map or scene is changed.
"""
from pathlib import Path
import argparse
import hashlib
import json
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SPRITES = ROOT / 'games/tbs/src/graphics/sprite'
CELL = 32
COUNT = 33
# Shared palette indices, not a new sprite palette.
CLOAK = {38: 38, 39: 39, 40: 39, 45: 45, 46: 46, 88: 46, 89: 88}
FRONT_FACE = {0xcc: 0xae, 0xd2: 0xae, 0xa7: 0x83, 0x7c: 0x58,
              0xa2: 0x83, 0x77: 0x58, 0xa1: 0x83, 0x09: 0x58,
              0x0f: 0x18, 0xde: 0xda, 0xdb: 0xda, 0x01: 0xda,
              0x0d: 0xda, 0x82: 0x83, 0xda: 0xda, 0x51: 0x83}
PROFILE_FACE = {0x5d: 0x83, 0x4f: 0xda, 0x5e: 0xae, 0xdf: 0x18,
                0x0e: 0x58, 0x84: 0xae, 0x83: 0xae, 0xdb: 0xda,
                0xdc: 0x58, 0xde: 0x83, 0x57: 0x58}


def load(sprite):
    return Image.open(SPRITES / f'spr_{sprite:03}.png')


def cell(sheet, index):
    return sheet.crop((0, index*CELL, CELL, (index+1)*CELL))


def silhouette(im):
    return im.point(lambda p: 255 if p else 0, mode='L')


def candidate(old, face, profile, index):
    new = old.point([CLOAK.get(i, i) for i in range(256)])
    new.putpalette(old.getpalette())
    direction = index % 3
    top = silhouette(old).getbbox()[1]
    # The hood follows each existing pose's vertical bob. The narrow inner
    # opening, not the whole head, receives the native facial pixels.
    if direction == 0:
        face_x, face_y = 13, top + 6
        for y in range(10, 16):
            for x in range(13, 20):
                v = face.getpixel((x, y))
                tx, ty = face_x + x - 13, face_y + y - 10
                if v in FRONT_FACE and old.getpixel((tx, ty)):
                    new.putpixel((tx, ty), FRONT_FACE[v])
        # Silver forelocks edge the face, preserving the hood silhouette.
        for x, dy, shade in [(12,5,0x82),(13,5,0xad),(14,5,0x82),
                            (12,6,0xdf),(12,7,0xad),(12,8,0x82),
                            (20,6,0xad),(20,7,0xdf),(20,8,0x82)]:
            if old.getpixel((x,top+dy)):
                new.putpixel((x,top+dy),shade)
    elif direction == 1:
        for y in range(12, 17):
            for x in range(17, 22):
                v = profile.getpixel((x,y))
                tx, ty = x, top+6+y-12
                if v in PROFILE_FACE and old.getpixel((tx,ty)):
                    new.putpixel((tx,ty),PROFILE_FACE[v])
        for x,dy,shade in [(16,5,0x82),(17,5,0xad),(16,6,0xdf),
                           (16,7,0xad),(16,8,0x82)]:
            if old.getpixel((x,top+dy)):
                new.putpixel((x,top+dy),shade)
    # Back view deliberately has no face or eyes. A thin seam follows the
    # existing hood/shoulder geometry; use only muted shared greys.
    if direction == 2:
        for y in range(top+4,top+12):
            for x in range(10,23):
                if old.getpixel((x,y)) in (40,45,46,88,89,218):
                    new.putpixel((x,y),39 if x < 17 else 38)
        for dy in (7,8,9):
            if old.getpixel((15,top+dy)):
                new.putpixel((15,top+dy),45)
    # Reuse pre-existing metal highlights rather than outlining the entire
    # garment. Tone them down to silver and retain the original pendant pivot.
    for y in range(top+13,CELL):
        for x in range(CELL):
            v=old.getpixel((x,y))
            if v in (130,173,208,223):
                new.putpixel((x,y),0x82 if v!=173 else 0xdf)
    assert new.mode == 'P' and new.getpalette() == old.getpalette()
    assert silhouette(new).tobytes() == silhouette(old).tobytes()
    return new


def display(frame, scale):
    rgba = frame.convert('RGBA')
    rgba.putalpha(silhouette(frame))
    return rgba.resize((CELL*scale,CELL*scale),Image.Resampling.NEAREST)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args(); out=args.out;out.mkdir(parents=True,exist_ok=True)
    old=load(499); source=load(64); mia=load(3)
    assert old.size==(CELL,CELL*COUNT)
    assert old.getpalette()==source.getpalette()==mia.getpalette()
    faces=(cell(source,0),cell(mia,1))
    revised=old.copy()
    frames=[]
    for i in range(COUNT):
        a=cell(old,i);b=candidate(a,*faces,i)
        revised.paste(b,(0,i*CELL))
        frames.append({'frame':i,'direction':i%3,'changed_pixels':sum(x!=y for x,y in zip(a.getdata(),b.getdata())),
                       'silhouette_preserved':True,'bounds':silhouette(b).getbbox()})
    revised.save(out/'spr_499.png')
    (out/'spr_499.tsv').write_bytes((SPRITES/'spr_499.tsv').read_bytes())
    panel=Image.new('RGB',(960,440),'#292b35');d=ImageDraw.Draw(panel)
    d.text((16,12),'JEZERA - native asset walking study (review only)',fill='white')
    columns=[('Native Mia',mia,(0,1,2)),('Native sprite 64',source,(0,1,2)),('Current 499',old,(0,1,2)),('Jezera candidate',revised,(0,1,2))]
    for n,(label,sheet,indices) in enumerate(columns):
        x=16+n*235;d.text((x,42),label,fill='white')
        for j,i in enumerate(indices):
            pic=display(cell(sheet,i),3); panel.paste(pic,(x+j*73-8,63),pic)
    d.text((16,172),'Candidate walk: six native poses; front, profile and back',fill='white')
    for j in range(6):
        for k in range(3):
            i=[30,15,18,21,24,27][j]+k
            pic=display(cell(revised,i),2);panel.paste(pic,(70+j*145,196+k*72),pic)
            if j==0:d.text((8,218+k*72),('Front','Side','Back')[k],fill='white')
    panel.save(out/'comparison.png')
    anim=[]
    for i in [30,15,18,21,24,27]:
        pic=Image.new('RGB',(660,300),'#292b35');d=ImageDraw.Draw(pic)
        d.text((20,12),'Current sprite 499',fill='white');d.text((350,12),'Jezera candidate',fill='white')
        for k in range(3):
            for n,sheet in enumerate((old,revised)):
                f=display(cell(sheet,i+k),3);pic.paste(f,(n*330+10+k*105,65),f)
        d.text((20,200),'Source walk timing: 9 engine frames per cell',fill='white')
        d.text((20,220),'Asset preview only - no mGBA runtime claim',fill='white')
        anim.append(pic)
    anim[0].save(out/'walk.gif',save_all=True,append_images=anim[1:],duration=150,loop=0,disposal=2)
    report={'source_sha256':hashlib.sha256((SPRITES/'spr_499.png').read_bytes()).hexdigest(),
            'candidate_sha256':hashlib.sha256((out/'spr_499.png').read_bytes()).hexdigest(),
            'frame_count':COUNT,'shared_palette':True,'timing_unchanged':True,'frames':frames,
            'evidence':'static_source_art_only','production_integrated':False}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
