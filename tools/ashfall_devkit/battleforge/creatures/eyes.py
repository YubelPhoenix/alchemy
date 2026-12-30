"""Eyes as Golden Sun draws them (the author, 29 December 2026: "golden sun eyes have details. its vertical pixel but some time more pixels is added beside the main row"; "do it for aja too").
Measured on the game's own faces (Isaac, Mia, the sword girl, Menardi): a lash two wide, a dark pupil over the eye's colour in one column, a point of white in the column behind it, the colour a shade
darker at the foot; the far eye is one column. Someone who has been hit has the far eye shut and her mouth open.
namaris_four.py calls `four`; `eyes.py aja` does Aja's sheet, and does nothing to a face that has been done."""
import sys; from pathlib import Path
import numpy as np; from PIL import Image
MON=Path(__file__).resolve().parents[4]/'games/tbs/src/graphics/monster'
def nearest(pal,c): p=np.array(pal[:672],float).reshape(-1,3)[1:]; return 1+int((((p-np.array(c,float))**2)*[.3,.59,.11]).sum(1).argmin())
def is_(rgb,what):
    r,g,b=(int(v) for v in rgb)
    return {'red':r>190 and g<90 and b<100,'teal':b>90 and g>90 and r<100 and abs(g-b)<50,'dark':r+g+b<150,'skin':r>200 and g>130 and 90<b<215 and r>b+20}[what]
def four(i,pal,name,hurt):
    """one front pose of Makaria, Keres or Alecto, in palette numbers"""
    P=np.array(pal[:768]).reshape(-1,3); o=i.copy(); at=lambda x,y:P[i[y,x]] if i[y,x] else (255,0,255); n=lambda *c:nearest(pal,c); eyes=[]; colour='teal' if name=='keres' else 'red'
    for y in range(2,50):
        for x in range(2,62):
            if not is_(at(x,y),colour) or is_(at(x,y-1),colour): continue
            if not is_(at(x,y-1),'dark'): continue
            if sum(is_(at(x+dx,y+dy),'skin') for dx,dy in ((1,0),(-1,0),(1,1),(-1,1),(0,2),(1,2)))<3: continue
            eyes.append((x,y))
    eyes=[e for e in eyes if e[1]==min(q[1] for q in eyes)][:2]
    for k,(x,y) in enumerate(sorted(eyes)):
        if name=='keres': o[y-1,x-1]=n(248,248,248); o[y,x-1]=n(200,224,224); continue        # her lash and pupil are there already
        lash,foot,white=(n(56,24,72),n(152,16,56),n(248,240,248)) if name=='makaria' else (n(40,8,16),n(152,16,40),n(248,240,240))
        if k==1 and hurt:                                                            # shut
            o[y-1,x]=o[y+1,x]=i[y+1,x+1]; o[y,x]=lash; o[y,x+1]=lash
            if is_(at(x-1,y+2),'skin'): o[y+2,x-1]=n(136,32,48)
            continue
        o[y+1,x]=foot
        if k==0:
            o[y-1,x-1]=lash; o[y,x-1]=white
            if is_(at(x-1,y+1),'dark'): o[y+1,x-1]=n(216,176,192)
    return o,len(eyes)
def melinoe(i,pal):
    """her struck pose: the near eye keeps its column, with a lash; the far one is shut, and her mouth is open"""
    P=np.array(pal[:768]).reshape(-1,3); o=i.copy(); n=lambda *c:nearest(pal,c); dark=lambda x,y:i[y,x]>0 and P[i[y,x]].sum()<150; skin=lambda x,y:i[y,x]>0 and is_(P[i[y,x]],'skin'); bars=[]
    for x in range(12,36):
        for y in range(16,30):
            if all(dark(x,y+q) for q in range(3)) and not dark(x,y-1) and skin(x,y-1) and (skin(x-1,y+1) or skin(x+1,y+1)): bars.append((x,y)); break
    if len(bars)>=2:
        (x,y),(u,v)=bars[0],bars[-1]; f=i[y-1,x]; o[y+2,x]=n(120,120,136); o[y-1,x-1]=o[y-1,x]=n(24,24,32); o[v:v+3,u]=f; o[v+1,u]=o[v+1,u+1]=n(24,24,32); o[v,u+1]=o[v+2,u+1]=f; o[y+3,(x+u+1)//2]=n(152,64,64)
    return o,len(bars)
def aja():
    """her right eye, on our left, is red and her left one blue, as on the map (tools/qa/test_aja_overworld_eyes.py)"""
    im=Image.open(MON/'aja.png'); pal=im.getpalette(); P=np.array(pal[:768]).reshape(-1,3); a=np.array(im); n=lambda *c:nearest(pal,c); done=0; skin,shade,rose=n(248,216,176),n(224,176,176),n(200,112,112)
    for k in range(a.shape[0]//64):
        f=a[k*64:k*64+64]; at=lambda x,y:P[f[y,x]] if f[y,x] else (255,0,255); E=[(x,y) for y in range(3,40) for x in range(3,60) if is_(at(x,y),'teal') and (is_(at(x+2,y),'teal') or is_(at(x-2,y),'teal')) and not is_(at(x,y-1),'teal') and not is_(at(x,y+1),'teal') and sum(is_(at(x+dx,y+dy),'skin') for dx,dy in ((0,1),(1,1),(-1,1),(0,2)))>=2]
        E=[e for e in E if e[1]==min(q[1] for q in E)]                                # her eyes, and not a stone lower down
        if len(E)!=2: continue
        (x,y),(u,_)=sorted(E); done+=1; hurt=not is_(at(x,y-1),'dark')
        for yy in range(y,y+5):                                                       # her face was a chequer of two pinks: light, with the shade along its edge
            for xx in range(x-1,u+2):
                if is_(at(xx,yy),'skin'): f[yy,xx]=shade if xx==x-1 or yy>=y+4 else skin
        f[y-1,x]=f[y-1,u]=n(16,16,24); f[y-1,x-1]=n(96,48,16); f[y,x-1]=n(248,248,248); f[y,x]=n(184,8,32); f[y+1,x]=n(240,72,72); f[y,u]=n(32,64,192); f[y+1,u]=n(88,152,248)          # her right eye is red, her left blue
        if hurt: f[y-1,u]=skin; f[y,u]=n(16,16,24); f[y,u+1]=n(96,48,16); f[y+1,u]=skin
        if is_(P[f[y+3,x+1]],'skin'): f[y+3,x+1]=rose
    o=Image.fromarray(a,'P'); o.putpalette(pal); o.save(MON/'aja.png'); print('aja: faces done',done)
if __name__=='__main__' and sys.argv[1:]==['aja']: aja()
