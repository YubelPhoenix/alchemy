"""Kaelen and Persephone (the author's own sheets, 30 December 2026: "this took a while"; "this took a very long time to make"). Same order as the four of Namaris (namaris_four.py), and brought in the same way:
the sheets themselves aren't touched, and what each needed after (faces, eyes, hair that moves, the backs of their casts) is in kaelen_finish.py and persephone_finish.py; the front is turned over so that she looks at the party, and the backs the sheets don't have (wind-up, hurt) are bent out of the one they do.
Persephone never touches the ground: her frames keep the height they were drawn at, and the shadow stays below.   kaelen_persephone.py write"""
import sys; from pathlib import Path
import numpy as np; from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent)); import namaris_four as N
NAMES=('kaelen','persephone'); FIRST_BATTLE=775; FIRST_MAP=777
m=lambda f:f[:,::-1]
def up(f,n): o=np.roll(f,-n,0).copy(); o[64-n:]=0; return o
def kaelen():
    s=clean(N.strip('kaelen','battle',64)); d=N.drop; idle=[d(m(s[k])) for k in range(4)]; back=d(m(s[4])); strike=d(m(s[7])); rear=d(m(s[8])); dash=np.roll(m(s[9]),1,0); cast=d(m(s[5])); hurt=d(m(s[6]))
    q=d(s[5]); arm=back.copy(); r=q.astype(int); gold=(r[...,0]>r[...,2]+50)&(r[...,0]>90); limb=(q[...,3]>0)&~gold; limb[:,:47]=0; limb[34:]=0                  # her free hand raised, as the front has it, behind her shoulder
    l=np.zeros_like(q); l[limb]=q[limb]; l=np.roll(l,(3,-4),(0,1)); put=(l[...,3]>0)&(back[...,3]==0); arm[put]=l[put]
    return np.stack([idle[0],back,idle[1],N.breath(back,1),idle[2],N.breath(back,1),dash,N.lean(back,-7,2),strike,rear,cast,arm,N.breath(cast,1),N.breath(arm,1),cast,arm,hurt,N.recoil(back,((28,40),(8,59),2.6),6),idle[3],back])
BLADES={6:((22,38),(6,55)),7:((26,35),(0,35)),8:((38,35),(63,35)),9:((43,27),(60,39))}
def clean(a):
    """Her four quick poses were cut from a pale ground, and a rim of it is left round the hair, the arms and the blade ("she has white around. you can see this on her damaged", the author, 30 December 2026).
    She has a dark line round all of her, her coat too: so whatever is pale, touches the empty ground and hangs together with no more than a few dots is rim, and goes. The blade itself is left alone."""
    from scipy.ndimage import label
    o=a.copy(); Y,X=np.mgrid[0:64,0:64]
    for i,((x0,y0),(x1,y1)) in BLADES.items():
        f=o[i]; t=np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2),0,1); blade=np.hypot(X-x0-t*(x1-x0),Y-y0-t*(y1-y0))<1.6
        for turn in range(3):
            on=f[...,3]>0; e=np.pad(~on,1,constant_values=True); out=e[:-2,1:-1]|e[2:,1:-1]|e[1:-1,:-2]|e[1:-1,2:]
            c=f[...,:3].astype(int); pale=on&~blade&(c.min(-1)>(140 if turn else 128))&(c.max(-1)-c.min(-1)<70); n,k=label(pale)
            for q in range(1,k+1):
                w=n==q
                if (w&out).any() and w.sum()<=9: f[w]=0
    return o
def persephone():
    s=N.strip('persephone','battle',64); f=[m(q) for q in s]; back=f[4]
    return np.stack([f[0],back,f[1],up(back,1),f[2],up(back,2),f[9],f[8],f[7],f[8],f[5],back,up(f[5],1),up(back,1),f[5],back,f[6],N.recoil(back,((0,1),(1,1),0),6),f[3],up(back,1)])
def write():
    pal=Image.open(N.MON/'nemesis.png').getpalette()
    for n,f in zip(NAMES,(kaelen,persephone)):
        a=N.paletted(f().reshape(-1,64,4),pal); a=__import__(n+'_finish').finish(a.reshape(-1,64,64)).reshape(-1,64).astype('uint8'); o=Image.fromarray(a,'P'); o.putpalette(pal); o.save(N.MON/f'{n}.png')
    N.NAMES=NAMES; N.FIRST_MAP=FIRST_MAP; N.write_map()
    for i in range(2):
        t=('anim\tframe 0 7, hold\nanim\tframe 0 13, frame 2 13, frame 4 13, frame 18 13, loop\n','anim\tframe 0 7, hold\nanim\tframe 0 16, frame 2 16, frame 4 16, frame 18 16, loop\n')[i]
        (N.SPR/f'spr_{FIRST_BATTLE+i}.tsv').write_text(t+'anim\tframe 6 13, frame 8 9, hold\nanim\tframe 10 31, frame 12 7, frame 14 7, jump 1\nanim\tframe 0 31, hold\nanim\tframe 16 31, hold\n')
if __name__=='__main__' and sys.argv[1:]==['write']: write()
