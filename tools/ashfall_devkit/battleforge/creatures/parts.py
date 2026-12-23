import sys,numpy as np
from PIL import Image,ImageDraw
M='games/tla/src/graphics/monster/'
def sp(n,k=0):
    import os; f=M+n+'.png'; f=f if os.path.exists(f) else 'games/tbs/src/graphics/monster/'+n+'.png'; return np.asarray(Image.open(f).crop((0,64*k,64,64*k+64))).copy()
P=Image.open('games/tbs/src/system/memory/basic.png').getpalette()[:672]; PAL=np.array(P).reshape(-1,3).astype('uint8'); PAL=np.vstack([PAL,np.zeros((32,3),'uint8')])
def show(o,a,x,y,z): o.paste(Image.fromarray(PAL[a]).resize((a.shape[1]*z,a.shape[0]*z),0),(x,y),Image.fromarray(np.uint8(a>0)*255).resize((a.shape[1]*z,a.shape[0]*z),0))
if __name__=='__main__':
    N=sys.argv[1:]; o=Image.new('RGB',(4*400,((len(N)+3)//4)*400),(70,62,96)); d=ImageDraw.Draw(o)
    for i,n in enumerate(N):
        x,y=i%4*400,i//4*400
        for g in range(0,64,8):
            d.line((x+g*6,y,x+g*6,y+384),fill=(95,86,125)); d.line((x,y+g*6,x+384,y+g*6),fill=(95,86,125)); d.text((x+g*6+1,y+1),str(g),fill='yellow'); d.text((x+1,y+g*6+1),str(g),fill='yellow')
        show(o,sp(n),x,y,6); d.text((x+300,y+386),n,fill='white')
    o.save('/tmp/play/parts.png')
