"""Nereth variants: each creature's own shading kept, its colours moved onto ramps of the shared battle palette."""
import numpy as np
from PIL import Image,ImageDraw
M='games/tla/src/graphics/monster/'
pal=np.array(Image.open('games/tbs/src/system/memory/basic.png').getpalette()[:672]).reshape(-1,3).astype(float)
def hsv(rgb):
    im=Image.fromarray(np.uint8(rgb.reshape(1,-1,3))).convert('HSV'); return np.asarray(im).reshape(-1,3).astype(float)
PH=hsv(pal)
def ramp(stops,l):
    xs=np.linspace(0,255,len(stops)); s=np.array(stops,float); return np.stack([np.interp(l,xs,s[:,k]) for k in range(3)],-1)
R={'violet':[(16,8,32),(64,32,104),(136,88,184),(232,208,248)],'moon':[(24,16,48),(88,72,128),(176,160,208),(248,240,255)],
'teal':[(0,24,40),(0,80,104),(56,176,184),(208,255,248)],'ember':[(40,0,24),(136,16,56),(224,72,96),(255,208,184)],
'bone':[(40,32,48),(112,96,104),(192,176,168),(248,240,224)],'gold':[(48,24,16),(136,88,24),(224,176,64),(255,248,184)],'ink':[(8,8,16),(32,32,56),(72,72,112),(152,152,200)]}
