"""The king's soldiers of Varethia: the Lost Age's helmeted swordsman, every pose his own, in what Varethia's guards wear on the map (spr_556): a brown helmet banded in steel, a steel coat, lilac sleeves,
tan boots. Their crest is plum. The king is false, but these men do not know it.      kings_soldier.py [--png SHEET.png]"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from palettes import *
VV.R.update(steel=[(24,24,40),(84,84,108),(156,156,180),(240,240,248)],helm=[(40,16,8),(96,44,16),(152,80,32),(216,152,88)],lilac=[(32,24,64),(80,64,136),(136,120,192),(208,200,240)],tan=[(48,28,12),(112,72,28),(176,128,56),(232,200,120)],plum=[(40,8,32),(88,24,64),(136,48,96),(192,112,152)])
def soldier(k):
    a=sp('red_warrior',k); H=np.array([VV.PH[i] if i<224 else (0,0,0) for i in range(256)])[a]; Y,_=np.mgrid[:64,:64]
    gold=(a>0)&(H[...,0]>18)&(H[...,0]<44)&(H[...,1]>70)&(H[...,2]>150); dome=np.nonzero(gold)[0].min()                          # where the helmet begins; what is above it is the crest
    def f(x,y,h,s,v,l):
        if (h>240 or h<14) and s>70 and y<dome+2: return 'plum',l*1.15+30                       # the crest
        if h<48 and s>60 and y<dome+14: return ('steel',l*.86) if l>196 else ('helm',l*1.02)       # the helmet, banded in steel
        if 14<h<48 and s>60 and v>90: return 'steel',l*.8                                        # shoulders, rims
        if 205<=h<=250 and s>90 and v>70: return 'steel',l*1.05+6                                # the coat
        if 150<h<205 and s>60: return 'lilac',l*1.1+18
        if (h>250 or h<=14) and s>70 and v>120 and y>dome+15: return 'tan',l*.82                    # the skirt
    return recol(a,f)
if __name__=='__main__':
    src=Image.open(M+'red_warrior.png'); F=[soldier(k) for k in range(src.height//64)]; im=Image.fromarray(np.vstack(F),'P'); im.putpalette(src.getpalette())
    if '--png' in sys.argv: im.save(sys.argv[-1])
    else: im.save('games/tbs/src/graphics/monster/kings_soldier.png')
