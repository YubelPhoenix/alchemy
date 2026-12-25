"""Nemesis, the last of Vaelen's guard (the author, 25 December 2026: "for the last guard. alter menradi and give her a sword", "change her hair too"). A first one had a new head, hair and coat: "that looks bad. you just
need to slighly alter menardi". So this is Menardi dot for dot: her hair is red, what was red is blue, the red marks about her eyes are gone, and a greatsword is where the scythe was, along the same line,
because she holds it in both hands ("it looks weird because menardi uses both hands for her scythe").      nemesis.py SHEET.png"""
import sys,os; sys.path.insert(0,os.path.dirname(__file__)); from palettes import *; import guards as G, swordswoman as SW, heads as HD, achlys as LE
WARM=(51,52,59,88,94,95,131,132,137,138,144,174,180,211); PALE=(9,15,173,210,223,130,14,167,179); SC=(12,18,31,45,40,41,39,46,89)
HAIR=(18,12,12,31,near((224,56,56)),near((248,112,112)))            # red, from its shade to its shine: true reds only, no orange among them
CUTS=(120,172,212,232,247)
SKIN={15:180,210:138,174:138,173:138,223:95,9:95,167:95,130:95,131:95,88:52,124:52,14:52}
BLUE={39:(24,32,80),40:(32,56,120),41:(48,80,160),42:(72,112,200),43:(16,24,56),46:(48,72,136),12:(24,32,72),18:(16,16,40),31:(40,64,136),45:(48,56,96)}
A_,S_,B_='all','scythe','blue'
# frame: hair (boxes: all of it / only its warm colours), face box, scythe (what, box), sword guard-tip-pommel, hands (boxes), legs (from row, shift)
F={0:([(20,8,39,23)],[(8,24,28,40),(36,22,39,28)],(28,13,34,22),[(A_,0,36,17,63),(A_,0,41,21,63),(A_,0,43,23,63),(S_,43,34,47,38),(S_,22,39,28,45)],((24,43),(2,52),(44,35)),[(26,38,31,42),(38,34,44,40)],(52,0)),
 1:([(25,8,42,25)],[(24,26,55,35),(31,36,55,45)],None,[(S_,42,31,50,48),(S_,16,34,20,37)],((41,43),(63,52),(18,35)),[(18,35,26,39)],None),
 6:([(37,12,54,28)],[(29,24,42,33),(52,24,58,33)],(44,17,50,26),[(A_,0,0,19,31),(A_,14,18,20,24),(A_,20,18,23,23),(B_,23,25,36,40),(S_,30,34,36,40)],((19,24),(1,9),(40,42)),[(20,24,26,30),(35,38,42,43)],None),
 7:([(8,12,27,28)],[(6,24,28,45),(26,24,33,35)],None,[(A_,42,0,63,26),(B_,30,30,38,38),(S_,27,34,34,40)],((44,25),(62,9),(26,40)),[(37,26,43,31)],None),
 8:([(19,13,37,27)],[(10,27,24,39),(33,24,40,36)],(26,17,33,26),[(A_,43,42,63,58),(S_,37,42,46,50)],((43,44),(63,56),(33,38)),[(36,38,43,43)],None),
 9:([(27,12,43,27)],[(23,24,31,35),(35,26,51,42)],None,[(A_,0,46,13,52)],((19,41),(0,51),(30,36)),[(20,37,27,40)],None),
 10:([(22,8,38,23)],[(8,23,24,36),(36,22,39,27)],(29,14,35,23),[(A_,0,47,23,63)],((20,47),(12,63),(23,41)),[(19,40,24,46),(36,34,43,40)],(52,0)),
 11:([(24,8,42,24)],[(24,24,55,33),(30,34,55,37)],None,[(A_,44,46,63,63),(A_,41,47,63,63),(A_,0,53,25,55),(S_,40,52,46,56)],((44,47),(50,62),(43,43)),[(40,41,45,46),(19,34,24,39)],None),
 12:([(20,8,37,22)],[(10,22,25,37)],(28,12,34,21),[(A_,0,45,20,63),(A_,0,47,22,63)],((20,47),(12,63),(23,41)),[(19,40,24,45),(47,12,58,21)],(51,-2)),
 13:([(27,8,43,24)],[(27,25,56,36)],None,[(A_,42,46,63,63),(A_,0,52,27,54)],((44,48),(50,62),(43,45)),[(41,42,45,46),(6,13,14,18)],(53,1)),
 16:([(8,10,28,21)],[(8,20,14,31),(24,8,41,24)],(12,16,21,24),[(A_,0,26,8,63),(S_,6,24,9,30),(A_,8,36,10,41),(B_,14,42,20,49),(S_,16,45,24,56)],((10,44),(2,60),(14,38)),[(11,38,16,45)],None),
 17:([(36,10,55,24)],[(22,8,38,26),(34,24,56,36)],None,[(A_,55,31,63,60),(A_,53,46,54,56),(S_,49,26,60,42),(B_,43,40,52,48),(S_,39,46,48,57)],((51,45),(58,60),(49,40)),[(48,37,51,43)],None)}
for k_ in (2,4): F[k_]=F[0]; F[k_+1]=F[1]                              # her own breathing
F[14]=F[12]; F[15]=F[13]
LEFT={52:(25,(40,41,41,39)),53:(25,(40,41,41,39)),54:(25,(41,42,40)),55:(25,(41,42,40)),56:(24,(40,41,42,39)),57:(24,(40,42,41,39)),58:(24,(41,42,41,39)),59:(23,(39,41,42,41,39)),60:(23,(40,41,42,41,39)),61:(23,(39,40,41,40,217)),62:(23,(217,43,43,217))}
RIGHT={52:(32,(40,42,41,39)),53:(32,(40,42,41,39)),54:(32,(40,42,41,39)),55:(32,(40,42,41,39)),56:(32,(40,42,41,40)),57:(32,(41,42,42,41,40)),58:(32,(39,41,42,42,41,40,40)),59:(33,(39,41,42,42,42,41,40)),60:(33,(217,39,40,41,42,42,41,40)),61:(34,(217,217,43,217,217,217,43,43))}
def legs(k):
    """her own two legs. The scythe hid most of the left one: its shaft is that of frames 10 and 12, its toe that of frame 0, seen from the front ("her idle legs look bad": it had been the right leg turned round)"""
    o=np.zeros((64,64),'uint8')
    for side,dx in ((LEFT,0),(RIGHT,-1 if k in(10,12,14) else 0)):
        for y,(x,t) in side.items(): o[y,x+dx:x+dx+len(t)]=t
    return o
# "the menardi hair strand needs to go": the curls that fly off her long hair, frame by frame
CURLS={0:[(0,24,21,45)],6:[(20,29,37,36),(54,26,63,36)],8:[(0,26,20,42),(35,23,42,33)],10:[(0,21,21,38)],12:[(0,23,20,40)],16:[(30,0,63,24)],1:[(42,22,63,46)],7:[(0,29,11,46),(25,24,40,32)],9:[(0,24,27,36),(43,24,63,44)],11:[(42,21,63,40)],13:[(42,22,63,40)],17:[(0,0,36,25)]}
for k_ in (2,4,14): CURLS[k_]=CURLS[0 if k_<14 else 12]; CURLS[k_+1]=CURLS[1 if k_<14 else 13]
def body(k):
    a=sp('menardi',k); top,low,face,scythe,_,hands,leg=F[k]; Y,X=np.mgrid[:64,:64]; box=lambda b:(X>=b[0])&(X<=b[2])&(Y>=b[1])&(Y<=b[3])
    H=np.array([p[0] for p in VV.PH]); S=np.array([p[1] for p in VV.PH]); hand=np.zeros((64,64),bool)
    for b in hands: hand|=box(b)
    for w,*b in scythe:
        m=box(b); m&=np.isin(a,SC) if w==S_ else (H[a]>135)&(H[a]<185)&(S[a]>90) if w==B_ else True
        if w!=A_: m&=~hand|(np.isin(a,(12,18)))
        a[m]=0
    if leg:
        r,dx=leg; a[r:]=0; l=legs(k) if k%2==0 else np.where(Y>=55,sp('menardi',1),0)
        if r<52 and k%2==0: l[r]=l[52]
        if k%2: l[53]=l[54]=l[55]=l[56]
        a=stack(np.roll(l,dx,1) if k%2 else l,a)
    hair=np.zeros((64,64),bool)
    for b in top: hair|=box(b)&(np.isin(a,WARM+PALE+(219,220,222,87,13,46,45,216,36)))
    for b in low: hair|=box(b)&np.isin(a,WARM)
    thin=np.zeros((64,64),int)
    for j in (-1,0,1):
        for i_ in (-1,0,1): thin+=np.roll(a>0,(j,i_),(0,1))
    for b in low: hair|=box(b)&np.isin(a,PALE)&(thin<=4)
    hair&=~hand&(a>0)
    for b in CURLS.get(k,()): m=box(b)&hair; a[m]=0; hair[m]=False
    if k in CURLS and k!=7:                                          # and the loose dots of their outline
        near_=np.zeros((64,64),bool)
        for b in CURLS[k]: near_|=box(b)
        for _ in range(3):
            n=sum(np.roll(a>0,(j,i_),(0,1)).astype(int) for j in(-1,0,1) for i_ in(-1,0,1)); a[near_&(n<=3)]=0
    a=HD.tidy(a,12); hair&=a>0
    o=a.copy(); L=VV.pal[a]@np.array((.3,.59,.11))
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
    return paint(a,o,k,hair,hand,box(face) if face else np.zeros((64,64),bool),L)
VV.R.update(navy=[(8,12,40),(24,44,104),(56,92,176),(168,200,248)],wine=[(32,0,16),(104,16,40),(176,44,72),(240,152,152)],pine=[(8,28,28),(24,72,64),(56,128,104),(168,224,192)],linen=[(96,84,88),(168,160,160),(224,220,216),(255,255,255)],
 gilt=[(72,40,16),(152,96,32),(224,176,56),(255,240,152)],coal=[(16,16,20),(48,48,56),(96,96,108),(168,168,180)],hide=[(24,12,12),(72,40,28),(128,80,48),(200,148,96)],silver_=[(56,60,76),(136,140,152),(200,204,212),(252,252,255)])
# main cloth, sleeves, trim, skirt, boots and cuffs, cape
VV.R.update(blk=[(8,8,8),(24,24,28),(60,60,66),(152,152,158)],blk2=[(12,12,14),(30,30,34),(62,62,68),(128,128,136)],blkc=[(4,4,6),(20,20,24),(48,48,54),(104,104,112)],blkb=[(0,0,0),(24,24,28),(72,72,80),(176,176,184)])
# her cape ("the cap needs to be red"): a dark red, deeper than her hair, or the hair would be lost on it. From the front, the boxes where it shows; from behind, those that are arm or skirt
CAPE_FRONT={0:[(20,33,25,51)],2:[(20,33,25,51)],4:[(20,33,25,51)],6:[(24,33,36,46)],8:[(34,33,46,42)],10:[(23,29,27,45)],12:[(3,30,23,44)],14:[(3,30,23,44)],16:[(29,26,48,41)]}
NOT_CAPE={1:[(17,24,27,63)],3:[(17,24,27,63)],5:[(17,24,27,63)],7:[(26,24,45,32),(6,46,18,63),(22,50,40,63)],9:[(18,26,33,37),(40,42,50,54)],11:[(18,24,27,63),(40,26,46,46)],13:[(0,12,27,31),(18,32,35,54),(40,43,46,54)],15:[(0,12,27,31),(18,32,35,54),(40,43,46,54)],17:[(46,26,53,44),(39,38,46,50)]}
VV.R.update(capered=[(24,0,8),(88,0,40),(152,0,48),(216,40,80)])
SCHEMES={'all black':('blk','blk2','blk2','blk','blkb','capered'),'navy and silver':('navy','linen','gilt','coal','navy','silver_'),'wine and cream':('wine','linen','gilt','coal','hide','silver_'),'green and gold':('pine','linen','gilt','coal','hide','silver_')}
SCHEME='all black'                                                       # the author: "all black and red hair"
def paint(a,o,k,hair,hand,face,L):
    """"she could use a better color scheme": her clothes in four cloths instead of Menardi's seven; every dot keeps its own light"""
    main,sleeve,trim,skirt,boot,cape=SCHEMES[SCHEME]; o=o.copy()
    for y,x in zip(*np.nonzero(a)):
        if hair[y,x] or face[y,x]: continue
        h,s,v=VV.PH[a[y,x]]; i=int(a[y,x]); l=L[y,x]; red=h<14 or h>185
        if hand[y,x]:
            if i in SKIN or i in (89,132,9,82): o[y,x]=SKIN.get(i,95)
            elif red and s>150 or l<95: o[y,x]=rc(boot,l*1.2+20)
            else: o[y,x]=138 if l>150 else 95                              # no stray colours among her fingers
            continue
        if y>=52 and (red and s>120 or i in (43,217,45)): q=boot,(l*1.5+40 if i in(39,40,41,42) else l)
        elif k%2==0 and y<52 and any(x0<=x<=x1 and y0<=y<=y1 for x0,y0,x1,y1 in CAPE_FRONT[k]) and (h>185 and s>60 and i not in (40,41,42) or l<62): q=cape,l*1.5+15
        elif red and s>150: q=(boot,l*1.6+40) if i in (40,41,42) and y<42 else (main,l*1.1+15) if y<42 else (skirt,l*.8+20)
        elif y>=55 and l<90: q=boot,l
        elif s<45: q=(cape,l*.95-25) if k%2 and not any(x0<=x<=x1 and y0<=y<=y1 for x0,y0,x1,y1 in NOT_CAPE[k]) else (sleeve,l) if l>150 and y<43 else (skirt,l*.85)
        elif 14<=h<60: q=(trim,l*1.1) if y>32 else (sleeve,l)
        elif 60<=h<=185: q=main,l*1.05+20
        elif y>=42: q=skirt,l*.8
        elif s<60: q=sleeve,l
        else: q=main,l*1.1+10
        o[y,x]=(18,12,31)[int(np.digitize(q[1],(95 if k%2 else 50,206 if k%2 else 150)))] if q[0]=='capered' else rc(*q)       # a dark true red, her hair the brighter one
    return o
# "it seems nemesis lacks width": without scythe and curls she was 21 dots across the shoulders, Achlys 31. Her own cape, as it hangs behind her (the back view, turned round), shows on both sides of her from the front,
# and she has shoulder plates. By frame: how far the cape lies to the left and to the right of where the turned back view has it; the two plates (their middle).
WIDE={0:((-3,9),((22,28),(41,28))),1:((-3,3),((24,28),(44,28))),6:((-2,5),((41,32),(56,32))),7:((-3,3),((10,33),(28,31))),8:((-4,6),((21,34),(39,33))),9:((-3,3),((27,31),(45,31))),10:((-3,8),((22,28),(41,28))),11:((-3,3),((24,28),(43,28))),12:((-3,8),((21,27),(40,27))),13:((-3,3),((25,28),(44,28))),16:((0,0),((13,29),(31,26))),17:((0,0),((36,28),(52,29)))}
for k_ in (2,4): WIDE[k_]=WIDE[0]; WIDE[k_+1]=WIDE[1]
WIDE[14],WIDE[15]=WIDE[12],WIDE[13]
PLATE=('....ooo','..ogggd','.ogLgdk','ogggddk','oddkkko','okoo...')      # a plate that slopes off the shoulder
SHADE={'o':1,'k':217,'d':13,'g':219,'L':222,'S':130}
def capes(k):
    """the cape alone, of a back view"""
    a=sp('menardi',k); b=body(k); S=np.array([p[1] for p in VV.PH]); m=(b>0)&np.isin(b,(18,12,31))&(S[a]<45); Y=np.mgrid[:64,:64][0]; m&=(Y>=F[k][0][0][3]+1)&(Y<56)
    for x0,y0,x1,y1 in NOT_CAPE[k]: m[y0:y1+1,x0:x1+1]=False
    return np.where(m,b,0)
def broad(b,k):
    (l,r_),plates=WIDE[k]; back=np.zeros_like(b)
    if (l,r_)!=(0,0):
        c=capes(k|1); c=c if k%2 else c[:,::-1]
        for d in (l,r_): back=stack(back,np.roll(c,d,1))
        back[:F[k|1][0][0][3]+4]=0
        for y in range(64):                                       # closed between the two, in the shade
            x=np.nonzero(back[y])[0]
            if len(x): g=back[y,x[0]:x[-1]+1]; g[g==0]=18; back[y,x[0]]=back[y,x[-1]]=18
    o=stack(back,b); hair=np.isin(b,(near((224,56,56)),near((248,112,112))))
    for cx,cy in plates:
        for y,row in enumerate(PLATE):
            for x,c in enumerate(row if cx<np.mean([p[0] for p in plates]) else row[::-1]):
                Y_,X_=cy-3+y,cx-3+x+(1 if cx<np.mean([p[0] for p in plates]) else -1)
                if c!='.' and 0<=X_<64 and not hair[Y_,X_]: o[Y_,X_]=SHADE[c]
    return o
def pose(k):
    dark=dict(blade=[(0,0,0),(8,8,8),(24,24,24),(136,136,140)],gold2=[(24,24,28),(72,72,80),(136,136,148),(216,216,224)],leather=[(24,0,0),(72,0,0),(136,8,8),(184,24,24)])   # "having a dark sword would look cool on her": black steel with a pale edge, a red grip
    old={n:VV.R[n] for n in dark}; VV.R.update(dark); s=SW.sword(*F[k][4]); VV.R.update(old); b=body(k)
    # "black gloves. the dark knight look": Menardi's own hands, finger for finger, in black leather with a dull shine, shut over the grip and edged in black against her coat
    h_=np.zeros((64,64),bool)
    for x0,y0,x1,y1 in F[k][5]: h_[y0:y1+1,x0:x1+1]=True
    h_&=np.isin(b,(180,138,95,52)); g=np.zeros_like(b)
    for y,x in zip(*np.nonzero(h_)): g[y,x]={180:222,138:220,95:13,52:217}[int(b[y,x])]
    if k in WIDE: b=broad(b,k)
    o=stack(s,b) if k%2 and k!=9 else stack(b,s); edge=np.zeros((64,64),bool)
    for j_,i_ in ((0,1),(0,-1),(1,0),(-1,0)): edge|=np.roll(h_,(j_,i_),(0,1))
    edge&=~h_&(b>0)&~np.isin(o,(12,18,31))&(s==0); o[edge]=1; o[h_]=g[h_]
    return HD.tidy(o,4)
NAMES={0:'standing',6:'wind-up',8:'attack',10:'step',12:'cast',16:'hurt'}
def sheet(name,ks=(0,6,8,10,12,16)):
    z=6; f_=ImageFont.load_default(26); o=Image.new('RGB',(len(ks)*390,860),(70,62,96)); d=ImageDraw.Draw(o)
    for i,k in enumerate(ks):
        for r in (0,1): show(o,pose(k+r),i*390+4,r*430+40,z); d.text((i*390+110,r*430+4),NAMES[k]+(', back' if r else ''),fill='white',font=f_)
    o.save(name)
if __name__=='__main__': sheet(sys.argv[1])
