"""Read-only fixed-focus map camera experiment, from map_grid.c.
Models screen-map writes, not arbitrary scene/camera history. Unknown initial
screen-map slots are never filled by guessing. Tick 0 is after CenterOnFollowedPoint.
"""
Q=65536
WIDTH,HEIGHT=240,160
FOCUS_X,FOCUS_Y=120,96
MAX_TICKS=600

def s32(n): return (n+2**31)%2**32-2**31

def signed_byte(n):
    if not -128<=n<=255: raise ValueError('Invalid signed layer byte')
    return (n+128)%256-128

def trunc(n,d): return n//d if n>=0 else -((-n)//d)

def camera_state(header,layers,focus_x,focus_y,height=0,ticks=0):
    if any(type(v) is not int or not -8192<=v<=8192 for v in (focus_x,focus_y,height)) or type(ticks) is not int or not 0<=ticks<=MAX_TICKS:
        raise ValueError('Invalid camera coordinates or ticks')
    if len(layers)!=3 or any(len(l)!=8 for l in layers): raise ValueError('Invalid layer layout')
    enabled=[bool(v) for v in header[4:7]]
    if enabled not in ([True,True,True],[True,False,False]): raise ValueError('Unverified enabled-layer pattern')
    if (header[2]-header[0])*8<WIDTH or (header[3]-header[1])*8<HEIGHT: raise ValueError('Unverified undersized camera bounds')
    view=[max(header[0]*8*Q,min((header[2]*8-WIDTH)*Q,(focus_x-FOCUS_X)*Q)),max(header[1]*8*Q,min((header[3]*8-HEIGHT)*Q,(focus_y-height-FOCUS_Y)*Q))]
    records=[]
    for li,l in enumerate(layers):
        ox,oy,sx,sy,dx,dy,mx,my=l
        if any(not 0<=v<=255 for v in (ox,oy,mx,my)): raise ValueError('Invalid unsigned layer byte')
        scale=[signed_byte(sx)*4096,signed_byte(sy)*4096]; speed=[signed_byte(dx)*4096,signed_byte(dy)*4096]; masks=[mx,my];offset=[ox*8*Q,oy*8*Q]
        phase=[0,0]; pos=offset[:]; ring=[None]*1024
        def next_pos():
            result=[]
            for a in range(2):
                b=s32((view[a]*scale[a])>>16)
                if speed[a]:
                    phase[a]=s32(phase[a]+speed[a]);b=(b+phase[a])&((masks[a]<<19)|0x7ffff)
                result.append(s32(b+offset[a]))
            return result
        def row(tx,ty):
            gx=trunc(tx,2)&127;gy=trunc(ty,2)&127
            for j in range(16):
                for cy in range(2):
                    for cx in range(2):
                        ring[((ty&30)+cy)%32*32+((tx&30)+2*j+cx)%32]=(((gx+j)%128)*2+cx,gy*2+cy)
        def column(tx,ty):
            gx=trunc(tx,2)&127;gy=trunc(ty,2)&127
            for j in range(11):
                for cy in range(2):
                    ring[((ty&30)+2*j+cy)%32*32+(tx&31)]=(gx*2+(tx&1),((gy+j)%128)*2+cy)
        if enabled[li]:
            start=next_pos();tx,ty=[trunc(n,8*Q) for n in start]
            for j in range(16 if speed[1] else 11):row(tx,ty+2*j)
        # CenterOnFollowedPoint calls SetCameraCenter, then UpdateLayerScroll.
        # Update advances all layers (including disabled layers), without shake.
        for _ in range(ticks+1):
            new=next_pos();tx,ty=[trunc(n,8*Q) for n in new]
            if (pos[0]^new[0])&0x80000:column(tx+30 if pos[0]<new[0] else tx,ty)
            if (pos[1]^new[1])&0x100000:row(tx,ty+20 if pos[1]<new[1] else ty)
            pos=new
        records.append(dict(layer=li,enabled=enabled[li],positionQ16=pos,phaseQ16=phase,scrollPixels=[n>>16 for n in pos],ring=ring))
    return dict(focus=[focus_x,focus_y,height],viewQ16=view,viewPixels=[v>>16 for v in view],cameraTicks=ticks,layers=records)

def visible_tiles(layer):
    sx,sy=layer['scrollPixels'];tx,ty=sx//8,sy//8;dx,dy=sx%8,sy%8
    for y in range((HEIGHT+dy+7)//8):
        for x in range((WIDTH+dx+7)//8):
            slot=((ty+y)&31)*32+((tx+x)&31)
            yield x*8-dx,y*8-dy,layer['ring'][slot],((tx+x)&255,(ty+y)&255)

def source_at(layer,x,y):
    sx,sy=layer['scrollPixels'];return layer['ring'][(((sy+y)//8)&31)*32+(((sx+x)//8)&31)]
