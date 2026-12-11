#!/usr/bin/env python3
"""Authored grassland sky: stable indexed geometry, celestial pixels invisible by day.
All anchors use RGB555, no runtime graphics swaps or extra VRAM. Original day
art retained as source, rare near-neighbour land colours merged for sky slots.
"""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
SOURCE=ROOT/'assets/battle_lighting/grassland_original.png'
TARGET=ROOT/'games/tbs/src/graphics/battle_bg/grassland.png'
# Slot -> original underlying sky colour, endpoint at sunset and night.
# Identical daytime colour hides celestial geometry until the sky darkens.
# Slot 92 is reserved for an optional cloud-edge star; unused in this layout.
# Restrained rose-gold sunset: consecutive cloud ramps change gradually in
# luminance and hue. Keep the sky/cloud boundary soft rather than making
# bright orange ribbons with purple outlines. Celestial slots match sky.
CELESTIAL={60:(96,(16,13,20),(24,26,27)),127:(96,(16,13,20),(15,19,23)),99:(95,(20,16,22),(9,14,20)),126:(96,(16,13,20),(11,16,24)),91:(97,(18,15,21),(10,15,22)),92:(94,(22,18,23),(12,17,24))}
SKY_SUN={93:(24,20,24),94:(22,18,23),95:(20,16,22),96:(16,13,20),97:(18,15,21),1:(30,26,23),2:(29,25,23),3:(28,24,23),4:(27,23,23),5:(26,22,23),6:(25,21,24),7:(25,21,23)}
SKY_NIGHT={93:(4,6,12),94:(3,5,11),95:(2,4,10),96:(1,3,8),97:(2,3,9),1:(7,9,15),2:(6,8,14),3:(5,8,14),4:(5,7,13),5:(4,7,13),6:(4,6,12),7:(4,6,12)}
def pack(c):return c[0]|c[1]<<5|c[2]<<10

def author():
    src=Image.open(SOURCE); idx=np.array(src); old=np.array(src.getpalette(),dtype=int).reshape(128,3)//8
    out=idx.copy(); pal=old.copy()
    # Merge each reclaimed colour with closest existing terrain colour.
    # Do not let terrain use a celestial palette slot or vice versa.
    candidates=[i for i in range(128) if i not in CELESTIAL and i not in SKY_SUN]
    for i,(base,_,_) in CELESTIAL.items():
        nearest=min(candidates,key=lambda j:sum((old[i]-old[j])**2))
        out[idx==i]=nearest; pal[i]=old[base]
    # 8-pixel waning crescent, high left in the open sky, with a subdued edge.
    # Place only over the original matching sky colour, never through trees.
    crescent=['   ##   ','  ##    ',' ##     ',' ##     ',' ##     ','  ##    ','   #### ','    ##  ']
    x0,y0=44,2
    for y,row in enumerate(crescent):
        for x,c in enumerate(row):
            if c=='#' and idx[y0+y,x0+x]==96:
                out[y0+y,x0+x]=60 if x in (1,2,3) else 127
    # Sparse small stars; no repetitive grid, no foreground overlays.
    for x,y in [(8,0),(24,3),(43,7),(54,1),(57,10),(151,2),(163,6),(176,10),(187,4),(199,0),(205,7),(237,3),(246,7),(230,10),(158,12)]:
        k=int(idx[y,x]); slot={95:99,96:126,97:91,94:92}.get(k)
        if slot is not None:out[y,x]=slot
    im=Image.fromarray(out,'P');im.putpalette((pal*8).ravel().tolist())
    return im

def endpoints():
    im=author(); p=np.array(im.getpalette()).reshape(128,3)//8
    sunset=[];night=[]
    for i,(r,g,b) in enumerate(p):
        lum=(2*r+4*g+b)/7
        # Warm low-angle light; cooler desaturated ground at night with
        # blue-grey foliage, and moonlit highlights on bright grass/rocks.
        s=(min(31,round(.75*r+.33*lum)),round(.58*g+.13*lum),round(.43*b+.18*lum))
        n=(round(.13*r+.12*lum),round(.20*g+.15*lum),round(.30*b+.32*lum))
        if i in SKY_SUN:s=SKY_SUN[i];n=SKY_NIGHT[i]
        if i in CELESTIAL:_,s,n=CELESTIAL[i]
        sunset.append(pack(s));night.append(pack(n))
    return sunset,night

def preview(path):
    im=author(); day=[pack(c) for c in np.array(im.getpalette()).reshape(128,3)//8];s,n=endpoints()
    def mix(a,b):return pack(tuple((((a>>k)&31)+((b>>k)&31)+1)//2 for k in (0,5,10)))
    states=[('Day',day),('Sunset',s),('Dusk',[mix(a,b) for a,b in zip(s,n)]),('Night',n)]
    panel=Image.new('RGB',(1024,532),(20,24,36));d=ImageDraw.Draw(panel)
    for i,(label,p) in enumerate(states):
        x=i%2*512;y=i//2*266;f=im.copy();f.putpalette([round(((c>>k)&31)*255/31) for c in p for k in (0,5,10)]);panel.paste(f.convert('RGB').resize((512,240),Image.Resampling.NEAREST),(x,y+22));d.text((x+8,y+5),label,fill='white')
    panel.save(path)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--preview',type=Path);p.add_argument('--check',action='store_true');a=p.parse_args();im=author()
    if a.check:
        saved=Image.open(TARGET);assert saved.tobytes()==im.tobytes() and saved.getpalette()==im.getpalette()
    else:im.save(TARGET)
    if a.preview:preview(a.preview)
