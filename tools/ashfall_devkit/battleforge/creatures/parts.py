import sys,numpy as np
from PIL import Image,ImageDraw
M='games/tla/src/graphics/monster/'
def sp(n,k=0):
    import os; f=M+n+'.png'; f=f if os.path.exists(f) else 'games/tbs/src/graphics/monster/'+n+'.png'; return np.asarray(Image.open(f).crop((0,64*k,64,64*k+64))).copy()
P=Image.open('games/tbs/src/system/memory/basic.png').getpalette()[:672]; PAL=np.array(P).reshape(-1,3).astype('uint8'); PAL=np.vstack([PAL,np.full((32,3),255,'uint8')])
def show(o,a,x,y,z): o.paste(Image.fromarray(PAL[a]).resize((a.shape[1]*z,a.shape[0]*z),0),(x,y),Image.fromarray(np.uint8(a>0)*255).resize((a.shape[1]*z,a.shape[0]*z),0))
