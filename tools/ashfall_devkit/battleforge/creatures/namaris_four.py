"""Makaria, Keres, Melinoe and Alecto of Namaris (the author's sheets of 29 December 2026: "we need to make sure they're properly facing the right direction in all their sprites and not backwards").
Drawn looking left from the front and right from behind; the game wants it the other way about, so all but the standing back are turned over. The sheets have one back and one back strike;
the backs for casting, hurt and the wind-up are made from those. Order as Vaelen's: 0/1 standing, 2-5 breathing, 6/7 wind-up, 8/9 strike, 10-15 cast, 16/17 hurt, 18/19 the fourth breath.
namaris_four.py write | SHEET.png"""
import sys; from pathlib import Path
import numpy as np; from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent)); import eyes
ROOT=Path(__file__).resolve().parents[4]; ART=ROOT/'tools/ashfall_devkit/battleforge/art/namaris'; MON=ROOT/'games/tbs/src/graphics/monster'
NAMES=('makaria','keres','melinoe','alecto')
def strip(name,part,size):
    a=np.asarray(Image.open(ART/f'{name}_{part}.png').convert('RGBA')).reshape(-1,size,size,4).copy(); a[a[...,3]<128]=0; return a
def drop(f,to=62):
    y=np.where(f[...,3].any(1))[0].max(); return np.roll(f,to-y,0)
def lean(f,top,down=0):
    """sheared from the feet: `top` pixels at the head"""
    o=np.zeros_like(f); ys=np.where(f[...,3].any(1))[0]; a,b=ys.min(),ys.max()
    for y in range(a,b+1): o[min(63,y+(down if y<b-12 else 0)*(1))]=np.where((r:=np.roll(f[y],round(top*(b-y)/(b-a)),0))[...,3:]>0,r,o[min(63,y+(down if y<b-12 else 0))])
    return o
def breath(f,n):
    if not n: return f
    o=f.copy(); ys=np.where(f[...,3].any(1))[0]; w=ys.max()-18
    o[n:w+1]=f[:w+1-n]; o[:n]=0; return o
# The back's weapon, hand to tip, and how far its head reaches round that line: cut off before the body bends, and put back whole in the hand.
BLADE={'makaria':((25,43),(10,59),2.6),'keres':((30,44),(8,62),6.5),'melinoe':((27,41),(11,58),2.6),'alecto':((31,41),(14,56),2.6)}
def turned(f,deg,cx,cy):
    """turned about a point, each pixel taken whole from the nearest of a drawing three times the size"""
    big=np.asarray(Image.fromarray(f).resize((192,192),0)); t=np.radians(deg); Y,X=np.mgrid[0:64,0:64]; x,y=X-cx,Y-cy
    u=np.rint((cx+x*np.cos(t)+y*np.sin(t)+.5)*3-.5).astype(int); v=np.rint((cy-x*np.sin(t)+y*np.cos(t)+.5)*3-.5).astype(int); ok=(u>=0)&(u<192)&(v>=0)&(v<192); o=np.zeros_like(f); o[ok]=big[v[ok],u[ok]]; return o
def recoil(f,cut,away):
    """the back, just hit: every row of her as it was drawn, slid over so that she bends `away` pixels at the head and most of it above the waist; the weapon stays straight and goes with her hand.
    (The author, 29 December 2026: the earlier ones, squashed and turned, "lack the detail and look cheap". From the front the sheets have the pose, and it is used as drawn.)"""
    Y,X=np.mgrid[0:64,0:64]; (hx,hy),(tx,ty),r=cut; dx,dy=tx-hx,ty-hy; n=dx*dx+dy*dy; k=((X-hx)*dx+(Y-hy)*dy)/n; far=np.hypot(X-hx-k*dx,Y-hy-k*dy)
    blade=(f[...,3]>0)&(k>.10)&(far<np.where(k>.5,r,2.4))&(Y>hy-2); arm=f.copy(); arm[~blade]=0; body=f.copy(); body[blade]=0
    ys=np.where(body[...,3].any(1))[0]; top,feet=ys.min(),ys.max(); waist=top+int((feet-top)*.58); o=np.zeros_like(f)
    def slide(y): return round(away*(.18*(feet-y)/(feet-waist) if y>waist else .18+.82*((waist-y)/(waist-top))**1.25))
    head=top+int((feet-top)*.24)
    for y in range(top,feet+1): o[y]=np.roll(body[y],slide(max(y,head)) if y<head else slide(y),0)
    h=o[top:head].copy(); o[top:head]=0; h=np.roll(h,1 if away>0 else -1,1); q=o[top+2:head+2]; q[h[...,3]>0]=h[h[...,3]>0]       # the head sinks between the shoulders, whole
    arm=np.roll(arm,slide(hy),1); put=(arm[...,3]>0)&(o[...,3]==0); o[put]=arm[put]; return o
def alike(f,like):
    """the same colours as she stands in: some of the sheet's poses came out duller. Each colour family is given the light and the hue it has in `like`."""
    from PIL import Image as I
    def fam(a):
        h,s,v=np.moveaxis(np.asarray(I.fromarray(a[...,:3]).convert('HSV')).astype(int),-1,0); on=a[...,3]>0
        red=(h<11)|(h>222); warm=(h>=11)&(h<48); cold=(h>=90)&(h<175); plain=(s<56)|(v<46)
        return [on&red&~plain,on&warm&~plain&(v>150),on&warm&~plain&(v<=150),on&cold&~plain]
    o=f.copy().astype(float); L=lambda c:(c[...,:3]*[.3,.59,.11]).sum(-1)
    for A,B in zip(fam(f),fam(like)):
        if A.sum()<6 or B.sum()<12: continue
        src=like[B][:,:3].astype(float); src=src[np.argsort(L(src))]; l=L(f[A].astype(float)); rank=np.argsort(np.argsort(l,kind='stable'),kind='stable')/max(1,len(l)-1); o[A,:3]=src[np.rint(rank*(len(src)-1)).astype(int)]
    return o.astype('uint8')
REACH={'makaria':(24,'k'),'keres':(24,'r'),'melinoe':(22,'k'),'alecto':(24,'r')}
def reach(f,name):
    """the back with an arm out to the left, for casting"""
    o=f.copy(); a=f[...,3]>0; ys=np.where(a.any(1))[0]; y=ys.min()+15; x=np.where(a[y])[0].min()+3
    sleeve={'k':((24,20,32),(56,48,72)),'r':((96,16,32),(160,32,48))}[REACH[name][1]]; skin=((232,184,144),(176,120,96))
    for i in range(12):
        yy=y-round(i*.35); xx=x-i; c=skin if i>8 else sleeve
        if xx<0: break
        o[yy,xx]=(*c[1 if i<=8 else 0],255); o[yy+1,xx]=(*c[0 if i<=8 else 1],255)
        if i<4: o[yy+2,xx]=(*sleeve[0],255)
    return o
def frames(name):
    s=strip(name,'battle',64); m=lambda f:f[:,::-1]
    idle=[drop(m(s[k])) for k in range(4)]; back=drop(s[4]); strike=drop(m(s[7])); rear=drop(m(s[8])); dash=np.roll(m(s[9]),1,0); cast=drop(m(s[5]))
    if name=='keres': back,rear,cast,strike,dash=[alike(q,idle[0]) for q in (back,rear,cast,strike,dash)]
    arm=reach(back,name); hurt=drop(m(s[6])); hurt=alike(hurt,idle[0]) if name=='keres' else hurt
    return np.stack([idle[0],back,idle[1],breath(back,1),idle[2],breath(back,1),dash,lean(back,-7,2),strike,rear,cast,arm,breath(cast,1),breath(arm,1),cast,arm,hurt,recoil(back,BLADE[name],6),idle[3],back])
def lab(c):
    c=np.asarray(c,float)/255; c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92); x=c@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]])/[.9505,1,1.089]
    f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def paletted(rgba,pal):
    """the nearest of the battle colours as the eye sees them; a hue may not turn into another, and where a drawing has two shades it keeps two"""
    p=lab(np.array(pal[:672]).reshape(-1,3)[1:]); flat=rgba.reshape(-1,4); on=flat[:,3]>0; u,i,n=np.unique(flat[on][:,:3],axis=0,return_inverse=True,return_counts=True); c=lab(u); q=np.zeros(len(u),int); C=np.hypot(p[:,1],p[:,2])
    for k,v in enumerate(c):
        ch=np.hypot(v[1],v[2]); d=(p-v)*[1.15,1,1]; e=(d**2).sum(1); turn=1-(p[:,1]*v[1]+p[:,2]*v[2])/(C*ch+1e-6); e+=np.where((ch>7)&(C>5),turn*ch*70,0)+np.where((ch>7)&(C<=5),ch*5,0)
        if v[2]>36 and v[1]<22: e+=np.where(p[:,2]<p[:,1]*1.9+18,900,0)                                # gold stays gold
        q[k]=1+e.argmin()
    o=np.zeros(len(flat),int); o[on]=q[i.reshape(-1)]; return o.reshape(rgba.shape[:-1]).astype('uint8')
def write():
    base=Image.open(MON/'nemesis.png'); pal=base.getpalette()
    for n in NAMES:
        a=paletted(frames(n).reshape(-1,64,4),pal)
        if n!='melinoe':                                                            # hers are drawn so already
            for k in (0,2,4,6,8,10,12,14,16,18): a[k*64:k*64+64],_=eyes.four(a[k*64:k*64+64],pal,n,k==16)
        else: a[16*64:17*64],_=eyes.melinoe(a[16*64:17*64],pal); print('melinoe',_)
        o=Image.fromarray(a,'P'); o.putpalette(pal); o.save(MON/f'{n}.png')
if __name__=='__main__' and sys.argv[1:] in (['write'],['battle']): write()
SPR=ROOT/'games/tbs/src/graphics/sprite'; FIRST_MAP=673; FIRST_BATTLE=669
def write_map():
    """front, side (looking right; the game turns it over for the left) and back; eleven poses, then the look aside (look.py)"""
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/sprites/story_people')); from look import look
    base=Image.open(SPR/'spr_668.png'); pal=base.getpalette(); script=(SPR/'spr_668.tsv').read_text()
    for i,n in enumerate(NAMES):
        s=paletted(strip(n,'map',32),pal); step=lambda k:[s[k],s[6+k],s[9+k]]; A,stand,B=step(0),step(1),step(2)
        face=[f.copy() for f in stand]                       # a blink: the row under the lashes closes
        src=strip(n,'map',32)
        for d,k in ((0,1),(1,7)):
            r=src[k].astype(int); eye=(r[...,3]>0)&((r[...,0]>190)&(r[...,1]<90)&(r[...,2]<90) if n in('makaria','alecto','persephone') else (r[...,1]>90)&(r[...,0]<60) if n in('keres','kaelen') else (r[...,:3].sum(-1)>560)&(np.arange(32)[:,None]>13)&(np.arange(32)[:,None]<19)); eye&=(np.arange(32)[:,None]<20)
            eye=eye&(np.arange(32)[:,None]<16)          # not what is red or white further down
            skin=paletted(np.array([[[232,184,144,255]]],'uint8'),pal)[0,0]; ys=np.where(eye.any(1))[0]
            if len(ys): f=face[d]; f[eye]=skin; dark=paletted(np.array([[[72,40,40,255]]],'uint8'),pal)[0,0]; f[ys.max()][eye[ys.max()]]=dark
        o=[stand,face,stand,stand,stand,A,A,stand,B,B,stand]; o=np.array([f for p in o for f in p])
        im=Image.fromarray(o.reshape(-1,32),'P'); im.putpalette(pal); im.save(SPR/f'spr_{FIRST_MAP+i}.png'); (SPR/f'spr_{FIRST_MAP+i}.tsv').write_text(script.replace('frame 33','frame 0')); look(FIRST_MAP+i)
def write_scripts():
    for i in range(4):
        (SPR/f'spr_{FIRST_BATTLE+i}.tsv').write_text('anim\tframe 0 7, hold\nanim\tframe 0 13, frame 2 13, frame 4 13, frame 18 13, loop\nanim\tframe 6 13, frame 8 9, hold\nanim\tframe 10 31, frame 12 7, frame 14 7, jump 1\nanim\tframe 0 31, hold\nanim\tframe 16 31, hold\n')
if __name__=='__main__' and sys.argv[1:]==['write']: write_map(); write_scripts()
