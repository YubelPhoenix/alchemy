"""Makaria, Keres, Melinoe and Alecto of Namaris (the author's sheets of 29 December 2026: "we need to make sure they're properly facing the right direction in all their sprites and not backwards").
Drawn looking left from the front and right from behind; the game wants it the other way about, so all but the standing back are turned over. The sheets have one back and one back strike;
the backs for casting, hurt and the wind-up are made from those. Order as Vaelen's: 0/1 standing, 2-5 breathing, 6/7 wind-up, 8/9 strike, 10-15 cast, 16/17 hurt, 18/19 the fourth breath.
namaris_four.py write | SHEET.png"""
import sys; from pathlib import Path
import numpy as np; from PIL import Image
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
    idle=[drop(m(s[k])) for k in range(4)]; back=drop(s[4]); strike=drop(m(s[7])); rear=drop(m(s[8])); dash=np.roll(m(s[9]),1,0); cast=drop(m(s[5])); hurt=drop(m(s[6])); arm=reach(back,name)
    return np.stack([idle[0],back,idle[1],breath(back,1),idle[2],breath(back,1),dash,lean(back,-7,2),strike,rear,cast,arm,breath(cast,1),breath(arm,1),cast,arm,hurt,lean(back,6,2),idle[3],back])
def paletted(rgba,pal):
    p=np.array(pal[:672],float).reshape(-1,3)[1:]; flat=rgba.reshape(-1,4); u,i=np.unique(flat[:,:3],axis=0,return_inverse=True); w=np.array([.3,.59,.11])**.5
    q=np.array([1+(((p-c)*w)**2).sum(1).argmin() for c in u.astype(float)]); o=q[i.reshape(-1)]; o[flat[:,3]==0]=0; return o.reshape(rgba.shape[:-1]).astype('uint8')
def write():
    base=Image.open(MON/'nemesis.png'); pal=base.getpalette()
    for n in NAMES:
        o=Image.fromarray(paletted(frames(n).reshape(-1,64,4),pal),'P'); o.putpalette(pal); o.save(MON/f'{n}.png')
if __name__=='__main__' and sys.argv[1:]==['write']: write()
SPR=ROOT/'games/tbs/src/graphics/sprite'; FIRST_MAP=673; FIRST_BATTLE=669
def write_map():
    """front, side (looking right; the game turns it over for the left) and back; eleven poses, then the breath (breathe.py)"""
    sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/sprites/story_people')); from breathe import breathe
    base=Image.open(SPR/'spr_668.png'); pal=base.getpalette(); script=(SPR/'spr_668.tsv').read_text()
    for i,n in enumerate(NAMES):
        s=paletted(strip(n,'map',32),pal); step=lambda k:[s[k],s[6+k],s[9+k]]; A,stand,B=step(0),step(1),step(2)
        face=[f.copy() for f in stand]                       # a blink: the row under the lashes closes
        src=strip(n,'map',32)
        for d,k in ((0,1),(1,7)):
            r=src[k].astype(int); eye=(r[...,3]>0)&((r[...,0]>190)&(r[...,1]<90)&(r[...,2]<90) if n in('makaria','alecto') else (r[...,1]>90)&(r[...,0]<60) if n=='keres' else (r[...,:3].sum(-1)>560)&(np.arange(32)[:,None]>13)&(np.arange(32)[:,None]<19)); eye&=(np.arange(32)[:,None]<20)
            skin=paletted(np.array([[[232,184,144,255]]],'uint8'),pal)[0,0]; ys=np.where(eye.any(1))[0]
            if len(ys): f=face[d]; f[eye]=skin; dark=paletted(np.array([[[72,40,40,255]]],'uint8'),pal)[0,0]; f[ys.max()][eye[ys.max()]]=dark
        o=[stand,face,stand,stand,stand,A,A,stand,B,B,stand]; o=np.array([f for p in o for f in p])
        im=Image.fromarray(o.reshape(-1,32),'P'); im.putpalette(pal); im.save(SPR/f'spr_{FIRST_MAP+i}.png'); (SPR/f'spr_{FIRST_MAP+i}.tsv').write_text(script.replace('frame 33','frame 0')); breathe(FIRST_MAP+i)
def write_scripts():
    for i in range(4):
        (SPR/f'spr_{FIRST_BATTLE+i}.tsv').write_text('anim\tframe 0 7, hold\nanim\tframe 0 13, frame 2 13, frame 4 13, frame 18 13, loop\nanim\tframe 6 13, frame 8 9, hold\nanim\tframe 10 31, frame 12 7, frame 14 7, jump 1\nanim\tframe 0 31, hold\nanim\tframe 16 31, hold\n')
if __name__=='__main__' and sys.argv[1:]==['write']: write_map(); write_scripts()
