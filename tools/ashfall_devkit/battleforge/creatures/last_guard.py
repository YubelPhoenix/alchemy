"""The last of Vaelen's guard (the author, 25 December 2026: "for the last guard. alter menradi and give her a sword", "change her hair too"). A first one had a new head, hair and coat: "that looks bad. you just
need to slighly alter menardi". So this is Menardi dot for dot: her hair is chestnut, what was red is blue, the red marks about her eyes are gone, and a greatsword is where the scythe was, along the same line,
because she holds it in both hands ("it looks weird because menardi uses both hands for her scythe").      last_guard.py SHEET.png"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from palettes import *; import guards as G, swordswoman as SW, heads as HD, leda as LE
WARM=(51,52,59,88,94,95,131,132,137,138,144,174,180,211); PALE=(9,15,173,210,223,130,14,167,179); SC=(12,18,31,45,40,41,39,46,89)
HAIR=(18,45,211,52,95,138)                                           # chestnut, from its shade to its shine
CUTS=(120,172,212,232,247)
SKIN={15:180,210:138,174:138,173:138,223:95,9:95,167:95,130:95,131:95,88:52,124:52,14:52}
BLUE={39:(24,32,80),40:(32,56,120),41:(48,80,160),42:(72,112,200),43:(16,24,56),46:(48,72,136),12:(24,32,72),18:(16,16,40),31:(40,64,136),45:(48,56,96)}
A_,S_,B_='all','scythe','blue'
# frame: hair (boxes: all of it / only its warm colours), face box, scythe (what, box), sword guard-tip-pommel, hands (boxes), legs (from row, shift)
F={0:([(20,8,39,23)],[(8,24,28,40),(36,22,39,28)],(28,13,34,22),[(A_,0,36,17,63),(A_,0,41,21,63),(A_,0,43,23,63),(S_,43,34,47,38),(S_,22,39,28,45)],((24,43),(2,52),(44,35)),[(26,38,31,42),(38,34,44,40)],(52,0)),
 1:([(25,8,42,25)],[(24,26,55,45)],None,[(S_,42,31,50,48),(S_,16,34,20,37)],((41,43),(63,52),(18,35)),[(18,35,26,39)],None),
 6:([(37,12,54,28)],[(29,24,42,33),(52,24,58,33)],(44,17,50,26),[(A_,0,0,19,31),(A_,14,18,20,24),(A_,20,18,23,23),(B_,23,25,36,40),(S_,30,34,36,40)],((19,24),(1,9),(40,42)),[(20,24,26,30),(35,38,42,43)],None),
 7:([(8,12,27,28)],[(6,24,28,45),(26,24,33,35)],None,[(A_,42,0,63,26),(B_,30,30,38,38),(S_,27,34,34,40)],((44,25),(62,9),(26,40)),[(37,26,43,31)],None),
 8:([(19,13,37,27)],[(10,27,24,39),(33,24,40,36)],(26,17,33,26),[(A_,43,42,63,58),(S_,37,42,46,50)],((43,44),(63,56),(33,38)),[(36,38,43,43)],None),
 9:([(27,12,43,27)],[(23,24,31,35),(35,26,51,42)],None,[(A_,0,46,13,52)],((19,41),(0,51),(30,36)),[(20,37,27,40)],None),
 10:([(22,8,38,23)],[(8,23,24,36),(36,22,39,27)],(29,14,35,23),[(A_,0,47,23,63)],((20,47),(12,63),(23,41)),[(19,40,24,46),(36,34,43,40)],(52,0)),
 11:([(24,8,42,24)],[(24,24,55,37)],None,[(A_,44,46,63,63),(A_,41,47,63,63),(A_,0,53,25,55),(S_,40,52,46,56)],((44,47),(50,62),(43,43)),[(40,41,45,46),(19,34,24,39)],None),
 12:([(20,8,37,22)],[(10,22,25,37)],(28,12,34,21),[(A_,0,45,20,63),(A_,0,47,22,63)],((20,47),(12,63),(23,41)),[(19,40,24,45),(47,12,58,21)],(51,-2)),
 13:([(27,8,43,24)],[(27,25,56,36)],None,[(A_,42,46,63,63),(A_,0,52,27,54)],((44,48),(50,62),(43,45)),[(41,42,45,46),(6,13,14,18)],(53,1)),
 16:([(8,10,28,21)],[(8,20,14,31),(24,8,41,24)],(12,16,21,24),[(A_,0,26,8,63),(S_,6,24,9,30),(A_,8,36,10,41),(B_,14,42,20,49),(S_,16,45,24,56)],((10,44),(2,60),(14,38)),[(11,38,16,45)],None),
 17:([(36,10,55,24)],[(22,8,38,26),(34,24,56,36)],None,[(A_,55,31,63,60),(S_,49,26,60,42),(B_,43,40,52,48),(S_,39,46,48,57)],((51,45),(58,60),(49,40)),[(48,37,51,43)],None)}
for k_ in (2,4): F[k_]=F[0]; F[k_+1]=F[1]                              # her own breathing
F[14]=F[12]; F[15]=F[13]
def legs():
    a=sp('menardi',0); o=np.zeros((64,64),'uint8'); o[52:,32:42]=a[52:,32:42]; o[60:,31:36]=0; o[59:,33:35]=0
    for y,x in zip(*np.nonzero(o)):                                   # where the scythe's edge lay on her foot
        if VV.PH[o[y,x]][1]<165 and VV.PH[o[y,x]][2]>90: o[y,x]=41 if y<61 else 13
    o[56:59,31:33]=0; m=o[:,::-1]; o2=np.zeros_like(o); o2[:,20:31]=m[:,22:33]; return np.where(o>0,o,o2)
def body(k):
    a=sp('menardi',k); top,low,face,scythe,_,hands,leg=F[k]; Y,X=np.mgrid[:64,:64]; box=lambda b:(X>=b[0])&(X<=b[2])&(Y>=b[1])&(Y<=b[3])
    H=np.array([p[0] for p in VV.PH]); S=np.array([p[1] for p in VV.PH]); hand=np.zeros((64,64),bool)
    for b in hands: hand|=box(b)
    for w,*b in scythe:
        m=box(b); m&=np.isin(a,SC) if w==S_ else (H[a]>135)&(H[a]<185)&(S[a]>90) if w==B_ else True
        if w!=A_: m&=~hand|(np.isin(a,(12,18)))
        a[m]=0
    if leg:
        r,dx=leg; a[r:]=0; l=legs() if k%2==0 else np.where(Y>=55,sp('menardi',1),0)
        if r<52 and k%2==0: l[r]=l[52]
        if k%2: l[53]=l[54]=l[55]=l[56]
        a=stack(np.roll(l,dx,1),a)
    hair=np.zeros((64,64),bool)
    for b in top: hair|=box(b)&(np.isin(a,WARM+PALE+(219,220,222,87,13,46,45,216,36)))
    for b in low: hair|=box(b)&np.isin(a,WARM)
    thin=np.zeros((64,64),int)
    for j in (-1,0,1):
        for i_ in (-1,0,1): thin+=np.roll(a>0,(j,i_),(0,1))
    for b in low: hair|=box(b)&np.isin(a,PALE)&(thin<=4)
    hair&=~hand&(a>0); o=a.copy(); L=VV.pal[a]@np.array((.3,.59,.11))
    for y,x in zip(*np.nonzero(a)):
        i=int(a[y,x])
        if face and box(face)[y,x]:
            fx,fy=x-face[0],y-face[1]
            if i in (12,18,31,45,39): o[y,x]=1 if i==18 and 1<=fx<=3 and 3<=fy<=7 else HAIR[1]    # the red marks: her hair's shade falls there instead
            elif i==89 or i in (131,132,88) and fx<=1: o[y,x]=95
            elif i in (40,41,42,46) or (H[i]<8 or H[i]>240) and S[i]>150: o[y,x]=near((56,112,72)) if fx<=2 and 3<=fy<=6 else HAIR[1]            # the eye itself
            elif 1<=fx<=5 and fy>=2 and i in SKIN: o[y,x]=SKIN[i]                                    # a living woman's skin: hers was white
            elif fx<=1 or fx>=5 or fy<=2:
                if hair[y,x]: o[y,x]=HAIR[int(np.digitize(L[y,x],CUTS))]
        elif hair[y,x]: o[y,x]=HAIR[int(np.digitize(L[y,x],CUTS))]
        elif i in (40,41,42) or hand[y,x] and (H[i]<8 or H[i]>240) and S[i]>185 and L[y,x]>75: o[y,x]=near(BLUE.get(i,BLUE[41]))
        elif i in BLUE and not hand[y,x]: o[y,x]=near(BLUE[i])
        elif y>=52 and i in BLUE: o[y,x]=near(BLUE[i])
        elif y>=50 and not hand[y,x] and (H[i]<8 or H[i]>240) and S[i]>150: o[y,x]=near(tuple(int(q*(.35+L[y,x]/255)) for q in (64,104,190)))
    return o
def pose(k):
    old=VV.R['leather']; VV.R['leather']=[(56,24,0),(112,56,0),(176,112,56),(224,176,112)]; s=SW.sword(*F[k][4]); VV.R['leather']=old; b=body(k)      # a pale wrapped grip, seen from hand to hand
    hands=np.zeros_like(b)
    for x0,y0,x1,y1 in F[k][5]: hands[y0:y1+1,x0:x1+1]=b[y0:y1+1,x0:x1+1]
    hands[~np.isin(hands,(131,132,88,89,9,167,174,210,124,82))]=0         # her fingers alone lie over the grip
    return HD.tidy(stack(s,b) if k%2 and k!=9 else stack(b,s,hands),4)
NAMES={0:'standing',6:'wind-up',8:'attack',10:'step',12:'cast',16:'hurt'}
def sheet(name,ks=(0,6,8,10,12,16)):
    z=6; f_=ImageFont.load_default(26); o=Image.new('RGB',(len(ks)*390,860),(70,62,96)); d=ImageDraw.Draw(o)
    for i,k in enumerate(ks):
        for r in (0,1): show(o,pose(k+r),i*390+4,r*430+40,z); d.text((i*390+110,r*430+4),NAMES[k]+(', back' if r else ''),fill='white',font=f_)
    o.save(name)
if __name__=='__main__': sheet(sys.argv[1])
