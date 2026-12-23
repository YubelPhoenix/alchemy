import sys,colorsys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[2]/'map_factory'))
from nereth_people import *
pal=np.array(picture(a(120)).getpalette()[:672]).reshape(-1,3)
def near(rgb): return 1+int((((pal[1:224]-np.array(rgb))*[.55,.75,.45])**2).sum(1).argmin())
def ramp(cols):
    """value 0..1 -> palette index along a colour ramp"""
    ix=[near(c) for c in cols]; return lambda v: ix[min(len(ix)-1,int(v*len(ix)))]
def hsv(i): h,s,v=colorsys.rgb_to_hsv(*(pal[i]/255)); return h*360,s,v
def remap(px,rule):
    l=np.arange(256)
    for i in np.unique(px):
        if i: l[i]=rule(*hsv(i),i)
    return l[px].astype('uint8')
def compose(H,B,hairset,nh,nb,below=20):
    out=B.copy(); tall=nh-top(H[0]); drop=nb-top(B[0])
    for f in range(FRAMES):
        neck=top(B[f])+drop; o=out[f]; o[:neck]=0; t=top(H[f])
        for y in range(tall+below):
            Y=neck-tall+y
            if not(0<=Y<32 and t+y<32): continue
            r=H[f][t+y]; m=(r>0) if y<tall else np.isin(r,hairset)
            o[Y]=np.where(m,r,o[Y])
    return out
def show(sheets,path,fs=(0,1,2,16,17,20,6)):
    o=Image.new('RGB',(len(fs)*132,len(sheets)*132),(80,80,110))
    for j,S in enumerate(sheets):
        for k,f in enumerate(fs):
            im=pal[S[f]%224].astype('uint8'); im[S[f]==0]=(80,80,110); o.paste(Image.fromarray(im).resize((128,128),0),(k*132,j*132))
    o.save(path)
