"""The Lamp Moth's young: the Lost Age's small moth at its own size, in the same dust and soot. Run with `write` to save the sheet."""
import sys; ARGS=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path.insert(0,__import__('os').path.dirname(__file__)); from lampmoth import *
SRC=np.asarray(Image.open(M+'moth.png')).astype('uint8')
def sootmoth(k):
    def f(x,y,h,s,v,l):
        head=9<x<24 and y<22
        if (h>228 or h<14) and s>90: return ('glow',150+l*.4) if head and k%2==0 else ('dust',l*.7)
        if v<100: return 'soot',l*1.5
        if head: return 'fur',l*.95
        return 'dust',l*.80
    return recol(SRC[32*k:32*k+32],f)
if __name__=='__main__':
    F=[sootmoth(k) for k in range(12)]; o=Image.new('RGB',(12*132,132),(52,48,76))
    for k in range(12): show(o,F[k],k*132,2,4)
    if ARGS==['write']: im=Image.fromarray(np.vstack(F),'P'); im.putpalette(Image.open(M+'harpy.png').getpalette()); im.save('games/tbs/src/graphics/monster/sootmoth.png')
    o.save('/tmp/play/z.png')
