import sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); from hm import *
MEN=frames(('tbs',33))
def shade(h,s_,v): return near(tuple(c*255 for c in colorsys.hsv_to_rgb(h/360,min(1,s_),min(1,v))))
# her hair in the colours of her battle art, lightest to darkest
HAIR=[near(c) for c in ((112,56,56),(176,112,112),(224,176,112),(248,224,176),(248,224,224),(248,248,224))]
def atropos():
    """Menardi's own sprite, every pixel where it was and as light as it was; only the colours are Atropos's."""
    out=np.zeros_like(MEN)
    for f in range(FRAMES):
        M=MEN[f]; o=out[f]; t=top(M); nb=t+13; lo=np.nonzero(M.any(1))[0][-1]
        for y,x in np.argwhere(M>0):
            h,s_,v=hsv(M[y,x]); red=(h>=285 or h<=20) and s_>.35; face=y<nb and f%3!=2
            if 38<=h<=170 and s_>.68 and h<62 and y>nb: o[y,x]=shade(42,.8,v*.95)     # gold sash
            elif 38<=h<=170 and s_>.08: o[y,x]=HAIR[0 if v<.55 else (1 if s_>.5 else 2) if v<.75 else 3 if s_>.35 or v<.9 else 4 if s_>.13 else 5]            # yellow hair to peach
            elif red and y<nb: 
                if h>=285 and h<345: o[y,x]=shade(345,.42,v*.72)                         # the pink mask to a dusky rose
                else: o[y,x]=M[y,x] if s_>.85 else shade(350,.5,v*.8)                    # eyes and headband stay red
            elif red and y>=lo-3: o[y,x]=shade(0,.38,v*.72)                              # boots
            elif red and y>=nb+3: o[y,x]=shade(0,0,v*.42)                                # red skirt and gloves to black steel
            elif red: o[y,x]=shade(300,.4,min(1,v*1.02))                                 # lilac top
            else: o[y,x]=M[y,x]
    return out
