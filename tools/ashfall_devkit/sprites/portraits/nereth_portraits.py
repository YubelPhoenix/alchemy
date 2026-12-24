"""Portraits for the people of Nereth: 32x32, fifteen colours of their own, as every portrait in Golden Sun and The Lost Age has.
Each keeps one original portrait's full shading, step for step, in new colours; the eyes, brows, mouth, crown and ribbon are drawn on top.
`nereth_portraits.py OUT` saves the six there as PNGs. None is in the game until the author has seen it."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
R = str(Path(__file__).resolve().parents[4]/'games')+'/'
def base(k):
    im=Image.open(f"{R}{'tbs' if k[0]=='b' else 'tla'}/src/graphics/ui/icons/icon_{k[1:]}.png"); return np.asarray(im).copy()
def spans(rows):
    m=np.zeros((32,32),bool); ks=sorted(rows)
    for z in range(ks[0],ks[-1]+1):
        a,b=(np.interp(z,ks,[rows[k][i] for k in ks]) for i in (0,1)); m[z,max(0,round(a)):round(b)+1]=True
    return m
def tone(a,face,F,H):
    o=np.zeros((32,32,3),int)
    for y in range(32):
        for x in range(32): o[y,x]=(F if face[y,x] else H)[a[y,x]]
    return o
def art(o,x,y,rows,K):
    for j,r in enumerate(rows):
        for i,c in enumerate(r):
            if c!=' ' and 0<=x+i<32 and 0<=y+j<32: o[y+j,x+i]=K[c]
def move(o,dx,dy,bg):
    n=np.empty_like(o); n[:]=bg
    for y in range(32):
        for x in range(32):
            if 0<=y-dy<32 and 0<=x-dx<32: n[y,x]=o[y-dy,x-dx]
    return n
SK=[(184,120,88),(216,152,120),(240,192,136),(248,224,168)]          # the skin of every fair face in the two games
W=(248,248,248)
def maelis():
    a=base('l64'); f=spans({12:(10,17),13:(8,18),14:(8,20),16:(8,22),20:(8,22),23:(9,21),25:(11,20),27:(14,18),31:(15,22)})
    h=[(32,24,64),(72,64,128),(112,104,176),(152,152,208),(192,192,240),(224,232,248)]; bg=(0,128,112)
    H={5:h[0],6:h[1],7:h[2],8:h[2],9:h[3],0xb:h[2],0xa:h[4],1:h[4],2:h[5],3:W,4:W,0xc:(208,24,56),0xd:bg,0xe:bg,0xf:W}
    F=dict(H); F.update({1:SK[0],2:SK[1],3:SK[2],4:SK[3]}); return tone(a,f,F,H)
def vaelen():
    a=base('l59'); f=spans({4:(9,17),6:(7,18),10:(7,20),14:(7,20),16:(6,21),20:(6,21),23:(8,19),26:(10,17),27:(13,20),31:(11,21)})
    h=[(104,40,8),(176,96,16),(224,160,24),(248,208,56),(248,248,136)]; bg=(120,24,176); eye=(24,104,232)
    H={5:h[0],6:h[1],7:h[2],8:h[2],1:h[3],2:h[4],3:h[4],4:W,9:h[4],0xa:W,0xb:h[0],0xd:bg,0xe:bg,0xf:W}
    F=dict(H); F.update({1:SK[0],2:SK[1],3:SK[2],4:SK[3],7:h[1]}); return tone(a,f,F,H)
def veyra():
    a=base('l67'); f=spans({12:(12,15),13:(10,19),14:(6,22),17:(6,22),18:(8,22),20:(9,22),23:(10,21),25:(13,20),26:(15,20),30:(15,22)})
    h=[(80,24,8),(152,80,8),(208,136,16),(240,184,32),(248,224,80),(248,248,184)]; bg=(16,64,184); k=(32,32,56)
    H={6:h[0],7:h[1],8:h[2],9:h[3],0xa:h[4],0xb:h[5],0:h[1],1:h[2],2:h[3],3:h[4],4:h[5],5:h[5],0xc:k,0xd:k,0xe:bg,0xf:W}
    F=dict(H); F.update({1:SK[0],0:SK[0],2:SK[1],3:SK[2],4:SK[3],5:SK[3]}); return tone(a,f,F,H)
def corvus():
    a=base('l65'); f=np.ones((32,32),bool); bg=(176,0,40)
    F={1:SK[0],2:SK[1],3:SK[2],4:SK[3],5:bg,6:(88,56,40),7:SK[2],0xa:SK[3],8:(40,48,120),9:(16,16,72),0xb:(80,104,168),0xc:(120,144,192),0xd:(168,184,216),0xe:(208,224,240),0xf:W}
    return tone(a,f,F,F)
def maud():
    a=base('l86'); f=np.ones((32,32),bool); bg=(0,144,96)
    F={1:SK[0],2:SK[1],3:SK[2],4:SK[3],5:(128,64,24),6:(56,24,8),7:(88,40,16),8:(128,64,24),9:(160,88,32),0xa:(200,120,56),0xb:(240,176,104),0xc:(240,176,104),0xd:(96,32,8),0xe:(216,56,0),0xf:bg}
    return tone(a,f,F,F)
def wen():
    a=base('b53'); f=spans({7:(13,17),8:(13,17),12:(9,25),16:(7,25),20:(7,26),24:(9,24),27:(14,18)}); bg=(248,176,16)
    h=[(16,16,48),(32,32,88),(48,56,128),(72,88,176),(136,168,232)]
    H={5:h[0],0xc:h[0],6:h[1],7:h[2],8:h[3],9:h[4],1:h[3],2:h[3],3:h[4],4:W,0xa:h[0],0xb:bg,0xd:(224,32,48),0xf:W}
    F=dict(H); F.update({1:SK[0],2:SK[1],3:SK[2],4:SK[3],0xa:h[0],0xb:(56,104,208),0xd:(136,168,232)}); return tone(a,f,F,H)

_m,_v,_y,_c,_d,_w=maelis,vaelen,veyra,corvus,maud,wen
S1,S2,S3,S4=SK
def key(h,**k): return {**{str(i):c for i,c in enumerate(h)},'a':S1,'b':S2,'c':S3,'d':S4,'W':W,**k}
def Maelis():
    """she has signed every order and slept badly after each: eyes turned away, mouth held down"""
    o=_m(); K=key([(32,24,64),(72,64,128),(112,104,176)],v=(136,48,200),V=(216,136,248),r=(208,24,56))
    art(o,8,12,["1112cddd",
                "00000cdd",
                "0v0Wbcdd",
                "bVv0bcdd",
                "dcbbcddd"],K)
    art(o,16,12,["dcb21111",
                 "db000000",
                 "dd0v0Wba",
                 "ddcVv0ba",
                 "dddcbbcb"],K)
    art(o,12,21,["daaaad",
                 "bdbbdb"],K)
    return o
def Vaelen():
    """she has never doubted herself: chin up, brows high, a smile that has already decided"""
    bg=(120,24,176); o=move(_v(),0,3,bg)
    K=key([(104,40,8),(176,96,16),(224,160,24),(248,208,56),(248,248,136)],n=(16,24,96),u=(24,104,232),l=(128,200,248),r=(216,40,72)); K['.']=bg
    K['q']=(200,72,80)
    art(o,4,0,["......W....W.....4......",
               "......4....W.....4......",
               "..4..44...344....43..3..",
               "..4..43...344...343..3..",
               "..34434..34443..3433.32.",
               "..344443344W44334433332.",
               ".3444u4444uW4433u3332u21",
               ".22333343333333322222111",
               ".3322221112221111222110 "],K)
    art(o,7,12,["c1111cdd",
                "1cddd1dd",
                "b0000add",
                "bWnu0cdd",
                "cWulbddd",
                "dcbbcddd",
                "ccdddddd"],K)
    art(o,15,12,["ddd1111c",
                 "dd1ccdd1",
                 "ddb00001",
                 "ddWnnu0b",
                 "ddWunlab",
                 "dddulbcb",
                 "dddcbbcb"],K)
    art(o,9,23,["ddddddddb",
                "ddaqqqaadd",
                "dddcqqcddd",
                "dddddddddd"],K)
    return o
def Veyra():
    """the Crown's own sword: brows driven down, teeth shut"""
    o=_y(); K=key([(80,24,8),(152,80,8),(208,136,16),(240,184,32)],v=(136,32,208),V=(224,136,248))
    art(o,6,12,["0012cdd",
                "a0000cd",
                "bWv000d",
                "cbVvbad",
                "ddccddd"],K)
    art(o,15,11,["33210000",
                 "dcc00001",
                 "da00000b",
                 "d000vW0a",
                 "ddbvVvbb",
                 "dddcbbcc"],K)
    art(o,14,23,["da00aad",
                 "bddcddb"],K)
    return o
def Corvus():
    """an old man who has buried too many: the brow heavy, the eye still sharp"""
    o=_c(); K=key([(16,16,72),(40,48,120),(80,104,168),(120,144,192)],k=(88,56,40),e=(208,224,240))
    art(o,13,7,["  33eee ",
                "a2233333",
                "ak112222",
                "bk0W0kab",
                "cbaaabba"],K)
    art(o,6,8,["333c",
               "122a",
               "bk0k",
               " baa"],K)
    art(o,9,21,["baakkaab"],K); art(o,9,22,["abccccba"],K)
    return o
def Maud():
    """her girl is somewhere she cannot follow: brows up in the middle, eyes wet"""
    o=_d(); K=key([(56,24,8),(88,40,16),(128,64,24),(160,88,32)],m=(160,88,32),M=(200,120,56))
    art(o,7,8,["dcccc22d",
               "ccc222dd",
               "a22cccdd",
               "c000000d",
               "aWm00mbd",
               "cWMmmbcd",
               "ddbWbcdd",
               "ddcccddd"],K)
    art(o,17,7,["d22ccccb",
                "dc222ccb",
                "dddc222b",
                "ddddccca",
                "dc000000",
                "ddWm00mb",
                "ddWMmmab",
                "dddbWbcb",
                "dddcccbc"],K)
    art(o,14,21,["caaaac",
                 "accccа".replace("а","a")],K); art(o,15,23,["dccd"],K)
    return o
def Wen():
    """nobody has told her to be afraid yet"""
    o=_w(); K=key([(16,16,56)],k=(16,16,56),r=(224,32,48),R=(240,152,120))
    art(o,13,23,["dadddadd",
                 "ddaaaddd",
                 "dddccddd"],K)
    art(o,9,21,["Rb"],K); art(o,22,21,["bRR"],K)
    art(o,25,8,[" kk  kk",      # the ribbon her mother ties
                "krRkkRr",
                "krrRrrr",
                "krrkrrk",
                " kk rRk",
                "     k "],K); return o
A=[Maelis,Vaelen,Veyra,Corvus,Maud,Wen]
if __name__ == '__main__':
    for f in A:
        p = f(); n = len({tuple(c) for c in p.reshape(-1, 3)}); assert n <= 15, (f.__name__, n)
        Image.fromarray(p.astype('uint8')).save(Path(sys.argv[1])/(f.__name__+'.png'))
