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
    h=[(40,32,64),(64,56,96),(96,88,136),(128,120,168),(168,160,200),(208,208,232)]; bg=(0,96,88)
    H={5:h[0],6:h[1],7:h[2],8:h[2],9:h[3],0xb:h[2],0xa:h[4],1:h[4],2:h[5],3:W,4:W,0xc:(152,24,72),0xd:bg,0xe:bg,0xf:W}
    F=dict(H); F.update({1:SK[0],2:SK[1],3:SK[2],4:SK[3]}); return tone(a,f,F,H)
def vaelen():
    a=base('l59'); f=spans({4:(9,17),6:(7,18),10:(7,20),14:(7,20),16:(6,21),20:(6,21),23:(8,19),26:(10,17),27:(13,20),31:(11,21)})
    h=[(104,56,0),(152,88,8),(200,136,24),(232,184,56),(248,224,120)]; bg=(80,32,136); eye=(48,104,208)
    H={5:h[0],6:h[1],7:h[2],8:h[2],1:h[3],2:h[4],3:h[4],4:W,9:h[4],0xa:W,0xb:h[0],0xd:bg,0xe:bg,0xf:W}
    F=dict(H); F.update({1:SK[0],2:SK[1],3:SK[2],4:SK[3],7:h[1]}); return tone(a,f,F,H)
def veyra():
    a=base('l67'); f=spans({12:(12,15),13:(10,19),14:(6,22),17:(6,22),18:(8,22),20:(9,22),23:(10,21),25:(13,20),26:(15,20),30:(15,22)})
    h=[(72,40,24),(128,72,16),(184,120,32),(224,168,56),(248,208,96),(248,240,176)]; bg=(24,72,112); k=(32,32,48)
    H={6:h[0],7:h[1],8:h[2],9:h[3],0xa:h[4],0xb:h[5],0:h[1],1:h[2],2:h[3],3:h[4],4:h[5],5:h[5],0xc:k,0xd:k,0xe:bg,0xf:W}
    F=dict(H); F.update({1:SK[0],0:SK[0],2:SK[1],3:SK[2],4:SK[3],5:SK[3]}); return tone(a,f,F,H)
def corvus():
    a=base('l65'); f=np.ones((32,32),bool); bg=(88,24,40)
    F={1:SK[0],2:SK[1],3:SK[2],4:SK[3],5:bg,6:(88,56,40),7:SK[2],0xa:SK[3],8:(48,48,80),9:(24,24,56),0xb:(88,88,120),0xc:(128,128,152),0xd:(168,168,184),0xe:(208,208,216),0xf:W}
    return tone(a,f,F,F)
def maud():
    a=base('l86'); f=np.ones((32,32),bool); bg=(48,104,72)
    F={1:SK[0],2:SK[1],3:SK[2],4:SK[3],5:(120,72,40),6:(40,16,8),7:(64,32,16),8:(88,48,24),9:(120,72,40),0xa:(152,96,56),0xb:(184,128,80),0xc:(224,144,72),0xd:(112,40,16),0xe:(184,80,32),0xf:bg}
    return tone(a,f,F,F)
def wen():
    a=base('b53'); f=spans({7:(13,17),8:(13,17),12:(9,25),16:(7,25),20:(7,26),24:(9,24),27:(14,18)}); bg=(208,112,40)
    h=[(24,24,48),(40,40,80),(56,64,120),(80,96,160),(128,152,208)]
    H={5:h[0],0xc:h[0],6:h[1],7:h[2],8:h[3],9:h[4],1:h[3],2:h[3],3:h[4],4:W,0xa:h[0],0xb:bg,0xd:(200,72,72),0xf:W}
    F=dict(H); F.update({1:SK[0],2:SK[1],3:SK[2],4:SK[3],0xa:h[0],0xb:(56,112,208),0xd:(120,184,248)}); return tone(a,f,F,H)

_m,_v,_y,_c,_d,_w=maelis,vaelen,veyra,corvus,maud,wen
S1,S2,S3,S4=SK
def Maelis():
    o=_m(); h=[(40,32,64),(64,56,96),(96,88,136),(128,120,168),(168,160,200),(208,208,232)]
    K={'0':h[0],'1':h[1],'2':h[2],'3':h[3],'4':h[4],'a':S1,'b':S2,'c':S3,'d':S4,'v':(120,56,168),'W':W,'r':(152,24,72)}
    # level, tired eyes: a dark lid, violet under it, a crease below
    art(o,8,12,["1abcdddd",
                "00011cdd",
                "b0vWacdd",
                "cb1vbcdd",
                "dcbbcddd"],K)
    art(o,16,12,["dcba1111",
                 "cb000001",
                 "db0Wv01a",
                 "dcbvv1ba",
                 "ddcbbbcb"],K)
    art(o,13,21,["babb"],K)                                              # a mouth that gives nothing away
    return o
def Vaelen():
    o=move(_v(),0,3,(80,32,136)); h=[(104,56,0),(152,88,8),(200,136,24),(232,184,56),(248,224,120)]; bg=(80,32,136)
    K={'0':h[0],'1':h[1],'2':h[2],'3':h[3],'4':h[4],'W':W,'a':S1,'b':S2,'c':S3,'d':S4,'u':(48,104,208),'n':(32,40,96),'.':bg}
    # the Crown of Rays: a band across the brow, a ray above each stud
    art(o,4,0,["......3....4.....3......",
               "......3....4.....3......",
               "..3..43...344...34...3..",
               "..43.43..13442..342.32..",
               "..143433213432132421321.",
               ".214443444344434333232 1",
               ".1434n4334nW433n3323n21 ",
               " 01221222112221122112210"],K)
    K['l']=(128,176,240)
    # half-lowered lids, a dark pupil, light at the foot of the eye; a faint, sure smile
    art(o,7,13,["c2221cdd",
                "b2ccc2dd",
                "a0000bdd",
                "dWnuabdd",
                "ddulcddd",
                "dccbcddd"],K)
    art(o,15,13,["dcc12221",
                 "dd2ccccb",
                 "db00000a",
                 "ddWunnab",
                 "dddluucb",
                 "dddcbbcb"],K)
    art(o,9,23,["dddddddddd","dddddddddd"],K); art(o,11,24,["bddddb"],K); art(o,11,25,["cbaabd"],K); art(o,12,23,["cc"],K)
    return o
def Veyra():
    o=_y(); K={'0':(72,40,24),'1':(128,72,16),'2':(184,120,32),'3':(224,168,56),'a':S1,'b':S2,'c':S3,'d':S4,'v':(120,56,176),'W':W,'k':(32,32,48)}
    art(o,6,13,["20000bdd",
                "bW0v0add",
                "cbvv0cdd",
                "dcbbcddd"],K)
    art(o,16,12,["cb100001",
                 "b000000a",
                 "dcWv0v0b",
                 "ddcvvvbb",
                 "dddcbbcc"],K)
    art(o,15,23,["baab"],K)
    return o
def Corvus():
    o=_c(); return o
def Maud():
    o=_d(); K={'0':(40,16,8),'1':(64,32,16),'2':(88,48,24),'3':(120,72,40),'a':S1,'b':S2,'c':S3,'d':S4}
    # worn out: brows lifted in the middle, lids half down, a line under each eye, the mouth turned down
    K['W']=(224,144,72); K['e']=(152,96,56); K['w']=W
    art(o,8,8,["cddccb",
               "cccb3d",
               "b33bdd",
               "d222bd",
               "a0112d",
               "cw0ebd",
               "dcbbdd",
               "ddcbcd"],K)
    art(o,17,8,["b3ccccb",
                "d33bccb",
                "ddb33bb",
                "dc22222",
                "b20011a",
                "ddwe0cb",
                "dddbbcb",
                "ddcbcdc"],K)
    art(o,15,21,["cbaab"],K); art(o,14,22,["cbdddcb"],K)
    return o
def Wen():
    o=_w(); K={'d':S4,'c':S3,'b':S2,'a':S1}
    art(o,14,24,["cbaabc"],K)
    K.update({'r':(200,72,72),'R':(248,144,120),'k':(24,24,48)})
    art(o,25,8,[" kk  kk",      # the ribbon her mother ties
                "krRkkRrk"[:7],
                "krrRrrrk"[:7],
                "krrkrrk",
                " kk rRk",
                "     k "],K); return o
A=[Maelis,Vaelen,Veyra,Corvus,Maud,Wen]
if __name__ == '__main__':
    for f in A:
        p = f(); n = len({tuple(c) for c in p.reshape(-1, 3)}); assert n <= 15, (f.__name__, n)
        Image.fromarray(p.astype('uint8')).save(Path(sys.argv[1])/(f.__name__+'.png'))
