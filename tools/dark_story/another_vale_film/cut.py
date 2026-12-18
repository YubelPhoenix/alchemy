import numpy as np
from PIL import Image
from scipy import ndimage as nd
A={'dry':Image.open('/tmp/v/vale2.png').convert('RGB'),'plaza':Image.open('/tmp/v/vale4.png').convert('RGB')}
HB={'dry':[(311,433,437,546),(183,568,297,660),(301,626,427,738),(62,1088,185,1202),(280,1048,394,1138),(334,1138,404,1250),(222,108,292,226)],
 'plaza':[(167,34,290,147),(318,54,386,162),(190,163,297,275),(334,210,403,322),(62,498,132,612),(150,458,268,547),(280,545,428,658)]}
TB={'dry':[(298,343,329,400),(200,487,232,545),(88,903,121,960),(248,874,282,943),(118,855,185,920),(408,1288,440,1345),(137,102,202,170)],'plaza':[(200,553,234,609),(72,664,104,717)]}
def cut(im,b,house):
    a=np.array(im.crop(b)).astype(int); r,g,bl=a[...,0],a[...,1],a[...,2]
    bg=(g>r+30)&(g>bl+60)&(g>120) if house else (g>r+50)&(g>bl+60)&(g>175)
    sh=(abs(r-g)<200)&(g>r+25)&(bl>r+15)&(g<150) if house else np.zeros_like(bg)
    m=~(bg|sh); m=nd.binary_opening(m,iterations=2 if house else 1); l,n=nd.label(m)
    if n: 
        k=1+np.argmax(nd.sum(m,l,range(1,n+1))); m=l==k
    m=nd.binary_closing(m,iterations=3); m=nd.binary_fill_holes(m)
    o=np.dstack([a,m*255]).astype('uint8'); return Image.fromarray(o)
CUT={k:[(b,cut(A[k],b,True)) for b in HB[k]] for k in HB}; TREE={k:[(b,cut(A[k],b,False)) for b in TB[k]] for k in TB}
if __name__=='__main__':
    W=Image.new('RGB',(1000,560),(255,0,255)); x=y=0
    for k in CUT:
        x=0
        for b,s in CUT[k]+TREE[k]: W.paste(s,(x,y),s); x+=s.width+4
        y+=130
    W.save('/tmp/v/cuts.png')
