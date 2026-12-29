"""The Lamp Moth's young: the Lost Age's small moth at its own size, in the same dust and soot. Run with `write` to save the sheet."""
import sys; WANT=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path.insert(0,__import__('os').path.dirname(__file__)); from lampmoth import *
SRC=np.asarray(Image.open(M+'moth.png')).astype('uint8')
def sootmoth(k):
    a=SRC[32*k:32*k+32]; o=np.zeros_like(a); P=np.array([VV.PH[i] if i<224 else (0,0,0) for i in range(256)])[a].astype(float); on=a>0; mx,mn=P.max(2),P.min(2); lum=P@(.3,.59,.11); s=(mx-mn)/np.maximum(mx,1); red=(P[...,0]>P[...,1]*1.25)
    w=ND.uniform_filter(on.astype(float),3); mix=.6*lum+.4*ND.uniform_filter(np.where(on,lum,0),3)/np.maximum(w,1e-6); pale=on&(s<.42)&(lum>105); edge=on&~ND.binary_erosion(on,np.ones((3,3)))
    for y,x in zip(*np.nonzero(on)): o[y,x]=ramp(FUR,mix[y,x]) if pale[y,x] else 217 if edge[y,x] and lum[y,x]<60 else ramp(WING,min(255,mix[y,x]*1.15+20))
    return o
if __name__=='__main__':
    F=[sootmoth(k) for k in range(12)]; o=Image.new('RGB',(12*132,132),(52,48,76))
    for k in range(12): show(o,F[k],k*132,2,4)
    if WANT==['write']: im=Image.fromarray(np.vstack(F),'P'); im.putpalette(Image.open(M+'harpy.png').getpalette()); im.save('games/tbs/src/graphics/monster/sootmoth.png')
    o.save('/tmp/play/z.png')
