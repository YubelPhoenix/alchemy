"""Aja a little broader (the author, 29 December 2026: "Aja is very skinny in all her sprites", then: "You just need to increase the width a bit"). His own polished sheet, pose for pose: a column or two is let in at the
chest and the legs, copied from the one beside it; nothing is scaled or drawn again. Two things go back to the older sheet at his word: her back ("I'd rather use the old one"), and the sword in her idle, which stood still
there and bobs and bends in the polished one ("Her idle looks unnatural now").        aja_fill.py OUT  |  aja_fill.py walk IN OUT"""
import sys,os; import numpy as np; from PIL import Image
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../art/aja/'); IDLE=(0,12,16,18,22,26)
def let_in(a,x,y0,y1,n):
    """n columns let in right of x on rows y0..y1; what is right of them moves over"""
    b=a.copy()
    for y in range(y0,y1+1):
        r=a[y]; new=[r[x-(i%2)] if r[x] and r[x-1] else r[x] for i in range(n)]; b[y]=np.concatenate([r[:x+1],new,r[x+1:]])[:64]
    return b
# where she is let out: chest column, last row of the chest, leg column (None: no legs apart from the body)
AT={0:(38,36,37),2:(47,32,40),4:(32,37,32),5:(33,42,36),6:(35,36,35),8:(37,36,40),28:(12,30,14),30:(18,34,21),32:(18,34,21),34:(33,44,33)}
def eyes(a):
    """"Her eyes just need to be a little closer together. Look how female eyes are": one dot between them, not two, each a dark lash over the same green. Returns where the left one is."""
    for y in range(4,40):
        for x in range(4,60):
            if a[y,x]==217 and a[y,x+3]==217 and a[y+1,x]==45 and a[y+1,x+3]==86:
                a[y:y+2,x]=a[y:y+2,x+2]; a[y:y+2,x+2]=a[y:y+2,x+1]; a[y,x+1]=a[y,x+3]=217; a[y+1,x+1]=a[y+1,x+3]=86; return x
    return None
def broader(a,k):
    e=eyes(a); x,waist,leg=AT[0 if k in IDLE or k-1 in IDLE else k if k==5 else k//2*2]; ys=np.nonzero(a.any(1))[0]; neck=ys.min()+11
    if k not in (5,28,29,30,31,32,33): a=let_in(a,x if e is None else e-2,ys.min(),neck,1)
    return let_in(let_in(a,x,neck+1,waist,2),leg,waist+1,63,1)
def back_legs(a,F,x):
    """the old back stood on her front legs; these are the leg she stands on in her attack, seen from behind (frame 30), once as it is and once turned round. x: between the two"""
    b=a.copy(); L=F[30][36:62,21:27].copy(); L[:,:1][np.isin(L[:,:1],[45,88,94,59,51])]=0; L[np.isin(L,[88,94,59,51,138,131])]=222; L=np.concatenate([L[:,:3],L[:,2:]],1)
    t=L[4:16,:3]; t[np.isin(t,[217,218,13,1,45])]=0                          # the other foot, which was in the way
    L[6:14,2]=np.where(L[6:14,2]==0,219,L[6:14,2]); L[25]=np.where(L[24]>0,45,0)
    keep=np.isin(b[36:62],[59,94,51,86,138]); keep[:,:x+4]=False; keep|=np.mgrid[:26,:64][1]<x-10; b[36:62]=np.where(keep,b[36:62],0)
    b[62:]=0
    for q,at in ((L[:,::-1],x-7),(L,x)): r=b[36:62,at:at+7]; b[36:62,at:at+7]=np.where(r>0,r,q)
    return b
def sheet(F,OLD):
    G=[]
    for k,f in enumerate(F):
        if (f>0).sum()<20: G.append(f); continue
        a=(OLD if k%2 and k<28 and k!=5 and k!=3 else F)[k].copy()
        if k in IDLE[1:]:                                                    # the sword and the hand that holds it: as they are in the first frame
            z=np.zeros((64,64),bool); z[30:,:31]=True; z[36:,31:]=False; a[z]=F[0][z]
        a=broader(a,k)
        if k%2 and k-1 in IDLE: a=back_legs(a,F,39)
        if k==7: a=back_legs(a,F,36)
        G.append(a)
    return G
def walk(A):
    """her map sprite: front, side, back, side; two dots broader from the shoulders down, one at the head"""
    G=[]
    for k in range(len(A)//32):
        a=A[32*k:32*k+32]; ys,xs=np.nonzero(a); top=ys.min(); neck=top+12; body=a[neck:]; q=np.nonzero(body)[1]; hx=np.nonzero(a[:neck])[1]; h=int(round((hx.min()+hx.max())/2)); c=h if k%2==0 else 12 if k%4==1 else 18                # beside her, the fall of hair gives the width
        def one(row,x,n):
            r=[row[x-(i%2)] if row[x] and row[x-1] else row[x] for i in range(n)]; return np.concatenate([row[:x+1],r,row[x+1:]])[:32]
        b=np.array([one(a[y],h-2 if y<neck else c,1 if y<neck and k%2==0 else 2 if k%2==0 else 1 if y<neck else 2) for y in range(32)])
        b=np.roll(b,-1,1); G.append(b)
    return np.vstack(G)
if __name__=='__main__':
    if sys.argv[1]=='walk': im=Image.open(sys.argv[2]); o=Image.fromarray(walk(np.array(im)),'P'); o.putpalette(im.getpalette()); o.save(sys.argv[3]); sys.exit()
    im=Image.open(A+'polished.png'); cut=lambda n: (lambda q: [q[64*k:64*k+64] for k in range(len(q)//64)])(np.array(Image.open(A+n)))
    o=Image.fromarray(np.vstack(sheet(cut('polished.png'),cut('old_backs.png'))),'P'); o.putpalette(im.getpalette()); o.save(sys.argv[1])
