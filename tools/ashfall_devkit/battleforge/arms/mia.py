#!/usr/bin/env python3
"""Mia with a sword: `mia.py TISIPHONE.dae .png SWORD.dae .png` (the author's Dark Dawn models). Her stance with a sword (sprite 600, made from her own frames 6 and 7,
breathing), her plain sword in steel, blue and gold (324) and the Moon Sword (own.py) in her hand (602). Run it on the old 324, which it reads for how she holds each pose."""
from own import *
def steel(h,s,v):
    if s<.35 and v>.6: return (.58,.06,min(1,v*1.03))               # the edge
    if .08<h<.17: return (.57,.16+.1*(1-v),min(1,.32+v*.72))       # its gold flat to steel
    return (.6,.62,.24+v*.72)                                       # the red to Mia's blue
P,T=load(sys.argv[1]); P=turn(P,-90,0,0)*[1.95,1.42,1.4]; tex=recolour(Image.open(sys.argv[2]),steel)
A=Image.new('RGBA',(128,64)); A.paste(tex,(0,0)); A.paste(recolour(Image.open(sys.argv[2]),lambda h,s,v:(.12,.75-.4*max(0,v-.5),min(1,.42+v*.8))),(64,0))
g=(P[...,1].max(1)<1.3)&(abs(P[...,0]).max(1)>.3); P[g,:,0]*=.62; T0=T.copy(); T=T.copy(); T[...,0]=np.mod(T[...,0],1.000001)*.998/2; T[g,:,0]+=.5
W,pal=frames(324); B,_=frames(303); rgb=np.array(pal).reshape(-1,3); ps=poses(324,303,'thin',3.9)
O=W                                                                    # her old sword: this file's own first version, `git show 0e52821f:.../spr_324.png`
from weigher import steady; ps=steady(ps); f=faced(ps,share=.75); fd=outward(ps,B)
for F in (f,fd):
    for i in (6,7):
        p=list(F[i]); ax=pose(np.array([[0,0,0],[0,1.,0]]),p); u=ax[1]-ax[0]; u=u/np.hypot(u[0],u[1]); p[0]-=u[0]*2.6; p[1]+=u[1]*2.6; F[i]=tuple(p)      # down into her fist
N=np.array([held(P,T,A,p,x,y,pal,'thin',1.06) for p,x,y in zip(f,O,B)]); PD,TD,AD=moon(sys.argv[3],sys.argv[4]); PD=np.where(PD[...,1:2]>0,PD*[.8,.9,1],PD*[.85,1,1]); D=np.array([held(PD,TD,AD,p,x,y,pal,'thin',1.04) for p,x,y in zip(fd,O,B)])
def sink(a,rows,by=1):
    """all above `rows` a pixel lower, and the row there closed up: she breathes from the knees"""
    o=a.copy(); o[by:rows+by]=a[:rows]; o[:by]=0; return o
def breath(f): return [f,sink(f,46),sink(sink(f,46),22)]      # rest; knees; and her head after
def stance(M):
    out=M.copy()
    for d in (0,1):
        for k,x in zip((0,2,4),breath(M[6+d])): out[k+d]=x
    return out
for n, M in ((600, B), (324, N), (602, D)):
    im = Image.fromarray(stance(M).astype('uint8').reshape(-1, 64), 'P'); im.putpalette(pal); im.save(S/f'spr_{n}.png')
