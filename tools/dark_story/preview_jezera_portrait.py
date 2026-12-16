#!/usr/bin/env python3
"""Detached 32x32 Jezera study using TLA icon 90; no runtime art is overwritten.
The original portrait's pixel topology and facial proportions are preserved.
All colors are GBA 5-bit aligned; index zero remains unused.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import argparse
ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'games/tla/src/graphics/ui/icons'
PALETTE = [
    (0,0,0), (144,104,104), (184,144,144), (224,192,184), (248,224,208),
    (40,24,40), (80,32,56), (128,48,72), (112,112,128), (176,176,184),
    (224,224,232), (224,168,48), (48,32,40), (152,144,160), (56,48,72), (248,248,248),
]

def neutral():
    im = Image.open(SOURCE / 'icon_90.png').copy()
    im.putpalette([c for rgb in PALETTE for c in rgb])
    # Convert the outside of the original hair silhouette into cloak fabric;
    # retain the native front locks and their existing texture.
    for y in range(32):
        for x in range(32):
            v=im.getpixel((x,y))
            if v in (5,6,7) and (x>=27 or (y<5 and x>=24)):
                im.putpixel((x,y), {5:5,6:6,7:7}[v])
            elif v in (8,9,10) and (x<=5 or x>=28) and y>=3:
                im.putpixel((x,y),{8:5,9:6,10:7}[v])
            elif v==7 and 5<x<27:
                im.putpixel((x,y),8)
    # Partly hidden horns within the native hair silhouette, not oversized.
    for x,y,v in [(8,0,12),(8,1,13),(9,1,13),(9,2,8),(10,2,13),(10,3,8),
                  (24,0,12),(23,1,13),(24,1,13),(23,2,8),(24,2,8)]:
        im.putpixel((x,y),v)
    # Black sclera and one gold iris per eye. Keep the brow and surrounding skin.
    for x,y,v in [(8,14,12),(9,14,11),(10,14,12),(9,15,12),(10,15,11),
                  (20,13,12),(21,13,11),(22,13,12),(21,14,12),(22,14,11)]:
        im.putpixel((x,y),v)
    # High collar and muted silver edging using original clothing silhouettes.
    for y in (28,29,30,31):
        for x in range(32):
            if im.getpixel((x,y))==14 and ((7<=x<=13) or (24<=x<=30)):
                im.putpixel((x,y),6 if y<30 else 7)
    for x,y in [(11,28),(12,29),(13,30),(14,31),(25,28),(24,29),(23,30),(22,31)]:
        im.putpixel((x,y),13)
    im.putpixel((19,31),13)
    return im

# Small expression deltas; preserve the silhouette and all unrelated pixels.
EXPRESSION = {
    'composed': [],
    'amused': [(16,23,3),(17,23,2),(18,23,2),(19,23,2),(20,22,1),(20,23,3)],
    'contempt': [(7,12,12),(8,12,12),(9,12,12),(10,12,2),(19,12,12),(20,12,12),(21,12,12),(16,23,2),(17,23,2),(18,23,3),(19,23,3)],
    'anger': [(7,12,2),(8,12,12),(9,13,12),(10,13,12),(19,13,12),(20,12,12),(21,11,12),(16,23,1),(17,23,1),(18,23,1),(19,23,1)],
    'surprise': [(7,11,12),(8,11,12),(9,11,12),(19,10,12),(20,10,12),(21,10,12),(8,13,12),(9,13,11),(20,12,12),(21,12,11),(17,23,12),(18,23,12),(17,24,1),(18,24,1)],
}

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    base=neutral(); originals=[('Native Mia', 'icon_03.png'),('Native Karst','icon_67.png'),('Native base 90','icon_90.png')]
    result=[]
    for name, changes in EXPRESSION.items():
        im=base.copy()
        for x,y,v in changes:im.putpixel((x,y),v)
        assert im.size==(32,32) and 0 not in set(im.getdata()) and len(set(im.getdata()))<=15
        assert all(c%8==0 for c in im.getpalette()[:48])
        im.save(a.out / f'jezera-{name}.png');result.append((name,im))
    panel=Image.new('RGB',(800,410),'#272936');d=ImageDraw.Draw(panel)
    d.text((16,12),'Native 32 x 32 source comparison (4x nearest neighbor)',fill='white')
    for i,(name,file) in enumerate(originals):
        x=16+i*156;im=Image.open(SOURCE/file).convert('RGB');panel.paste(im.resize((128,128),Image.Resampling.NEAREST),(x,35));d.text((x,169),name,fill='white')
    panel.paste(base.convert('RGB').resize((128,128),Image.Resampling.NEAREST),(484,35));d.text((484,169),'Jezera study',fill='white')
    d.text((16,211),'Expression candidates — not integrated',fill='white')
    for i,(name,im) in enumerate(result):
        x=16+i*156;panel.paste(im.convert('RGB').resize((128,128),Image.Resampling.NEAREST),(x,233));d.text((x,367),name.capitalize(),fill='white')
    panel.save(a.out/'comparison.png')

if __name__=='__main__':main()
