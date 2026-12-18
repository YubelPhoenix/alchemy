"""Read-only terrain model of Ashfall terrain.c (UBFIX semantics).
Coordinates are actor x/z, not visual layer scroll positions. No actor/event simulation.
"""
import re
from functools import lru_cache
from collections import Counter
from PIL import Image
Q=65536
NAMES=('FLAT','SLOPE_X','SLOPE_Y','STEP_SUM_DIAGONAL','STEP_DIFFERENCE_DIAGONAL','BEND_SUM_DIAGONAL','BEND_DIFFERENCE_DIAGONAL','ROUNDED_SQUARE','STEP_X','STEP_Y','BEND_X','BEND_Y','SAMPLE_TABLE','SAMPLE_TABLE_MIRRORED','FLAT_B','FLAT_C')
COLORS={-1:(57,111,204),0:(58,163,110),1:(229,169,55),2:(194,65,73),None:(115,115,115)}
RESULTS={-1:'COLLISION_TOO_LOW',0:'COLLISION_NONE',1:'COLLISION_TOO_HIGH',2:'COLLISION_IMPASSABLE',None:'OUTSIDE_KNOWN_GRID'}

def tables(text):
    out=[]
    for name,allowed in [('gTerrain_LerpWeightTable',{0,1}),('gTerrain_SampleIndexTable',{0,1,2})]:
        m=re.search(r'const\s+u8\s+'+name+r'\[256\]\s*=\s*\{([^}]+)\}',text)
        if not m:raise ValueError('Missing terrain table '+name)
        body=re.sub(r'//[^\n]*|/\*.*?\*/','',m[1],flags=re.S)
        if not re.fullmatch(r'[\d,\s]+',body):raise ValueError('Unsupported terrain table syntax')
        v=tuple(int(s) for s in body.split(',') if s.strip())
        if len(v)!=256 or not set(v)<=allowed:raise ValueError('Invalid terrain table '+name)
        out.append(v)
    return tuple(out)

def trunc(a,b):return a//b if a>=0 else -((-a)//b)
def height(shape,x,z,lookup):
    if not (len(shape)==4 and all(0<=v<=255 for v in shape) and 0<=x<16 and 0<=z<16):raise ValueError('Invalid terrain shape or local pixel')
    k=shape[0]&15
    a,b,c=((v if k==11 or v<128 else v-256)*8*Q for v in shape[1:])
    def lerp(a,b,n,d):return a+trunc((b-a)*n,d)
    if k in (0,14,15):return a
    if k in (1,2):return lerp(a,b,x if k==1 else z,16)
    if k in (3,4):
        n=x+z-15 if k==3 else z-x
        return a if n<0 else b if n>0 else max(a,b)
    if k in (5,6):
        n=x+z-15 if k==5 else z-x;d=15 if k==5 else 16
        return lerp(a,b,n+15,d) if n<0 else b if n==0 else lerp(b,c,n,d)
    if k==7:return (a,b)[lookup[0][z*16+x]]
    if k in (8,9):return a if (x if k==8 else z)<8 else b
    if k in (10,11):
        n=x if k==10 else z
        return lerp(a,b,n,8) if n<8 else lerp(b,c,n-8,8)
    return (a,b,c)[lookup[1][z*16+(x if k==12 else 15-x)]]

@lru_cache(maxsize=4096)
def raster(shape,lookup):return tuple(height(shape,x,z,lookup) for z in range(16) for x in range(16))

def collision(behavior,target,ground):
    if behavior==255:return 2
    delta=target-ground
    return 1 if delta>8*Q else -1 if delta< -12*Q else 0

def behavior_name(b):
    if b==0:return 'MB_NORMAL'
    if 1<=b<=239:return 'SCENE_EVENT_ID (step/examine/exit context-dependent)'
    return {240:'MB_ENCOUNTER_GROUND_1',241:'MB_ENCOUNTER_GROUND_2',242:'MB_JAR',243:'MB_BARREL',244:'MB_WOODEN_BOX',245:'MB_GRAVE',246:'MB_BOOKS',247:'MB_WELL',249:'MB_JUMP_FORWARD_UNREACHED',250:'MB_DESERT_SAND',252:'MB_LEDGE',253:'MB_CLIMB',254:'MB_JUMP_FORWARD',255:'MB_WALL'}.get(b,'UNNAMED_BEHAVIOR')

def cell_index(d,layer,x,z):
    if layer not in range(3) or not(0<=x<2048 and 0<=z<2048):raise ValueError('Terrain coordinates outside supported nonnegative domain')
    ox,oy=d['layers'][layer][:2]
    idx=(oy//2)*128+ox//2+(z//16)*128+x//16
    # Engine adds linear offsets, not independent visual x/y wrapping.
    return idx if 0<=idx<len(d['cells']) else None

def ground_height(d,lookup,layer,x,z,ground):
    """The height portion of point(), without raster or diagnostic probes."""
    idx=cell_index(d,layer,x,z)
    if idx is None:return ground
    _,_,s=d['cells'][idx]
    return height(tuple(d['shapes'][s]),x%16,z%16,lookup)

def point(d,lookup,layer,x,z,ground):
    idx=cell_index(d,layer,x,z)
    out=dict(actorPixel=[x,z],layer=layer,visualLayerEnabled=bool(d['header'][4+layer]),localPixel=[x%16,z%16],actorGroundQ16=ground)
    if idx is None:return out|dict(result=RESULTS[None],collisionCode=None)
    p,b,s=d['cells'][idx];shape=tuple(d['shapes'][s]);h=height(shape,x%16,z%16,lookup);code=collision(b,h,ground);r=raster(shape,lookup)
    return out|dict(grid=[idx%128,idx//128],linearCellIndex=idx,metatile=p&4095,behavior=b,behaviorName=behavior_name(b),shape=s,shapeDefinition=shape,terrainKind=NAMES[shape[0]&15],heightQ16=h,heightPixels=h/Q,deltaQ16=h-ground,collisionCode=code,result=RESULTS[code],shapeMinPixels=min(r)/Q,shapeMaxPixels=max(r)/Q,heightGridQ16=[r[k:k+16] for k in range(0,256,16)],movementProbes=[movement_probe(d,lookup,layer,x*Q,z*Q,ground,h) for h in range(0,16,2)])

def bounds(d):return tuple(n*8 for n in d['header'][:4])

def render(d,lookup,layer,ground,mode):
    if layer not in range(3) or mode not in ('height','collision'):raise ValueError('Invalid terrain layer or mode')
    x0,z0,x1,z1=bounds(d);im=Image.new('RGB',(x1-x0,z1-z0));items=[];low=None;high=None;beh=Counter();kinds=Counter();counts=Counter();cache={}
    for z in range(z0//16*16,z1,16):
        for x in range(x0//16*16,x1,16):
            idx=cell_index(d,layer,x,z);box=(max(x,x0)-x,max(z,z0)-z,min(x+16,x1)-x,min(z+16,z1)-z);area=(box[2]-box[0])*(box[3]-box[1])
            if idx is None: key=None;counts[None]+=area
            else:
                p,b,s=d['cells'][idx];shape=tuple(d['shapes'][s]);key=(b,shape);r=raster(shape,lookup);region=tuple(r[yy*16+xx] for yy in range(box[1],box[3]) for xx in range(box[0],box[2])) if area!=256 else r
                lo,hi=min(region),max(region);low=lo if low is None else min(low,lo);high=hi if high is None else max(high,hi);beh[b]+=area;kinds[shape[0]&15]+=area
                ck=(key,box)
                if ck not in cache:cache[ck]=Counter(collision(b,h,ground) for h in region)
                counts.update(cache[ck])
            items.append((x,z,key,box))
    tiles={}
    for x,z,key,box in items:
        if key not in tiles:
            tile=Image.new('RGB',(16,16),COLORS[None]);
            if key is not None:
                b,shape=key;r=raster(shape,lookup)
                if mode=='collision':tile.putdata([COLORS[collision(b,h,ground)] for h in r])
                else:
                    # Height is shown even for walls. Linear map-local grayscale.
                    span=max(1,high-low);tile.putdata([(v,v,v) for v in (max(0,min(255,round(30+225*(h-low)/span))) for h in r)])
            tiles[key]=tile
        im.paste(tiles[key].crop(box),(x+box[0]-x0,z+box[1]-z0))
    return im,dict(mode=mode,layer=layer,visualLayerEnabled=bool(d['header'][4+layer]),actorBoundsPixels=[x0,z0,x1,z1],actorGroundQ16=ground,heightRangeQ16=[low,high],collisionPixels={RESULTS[k]:v for k,v in counts.items()},behaviorPixels=dict(beh),terrainKindPixels={NAMES[k]:v for k,v in kinds.items()},assumption='Initial source cells; actor coordinates; sampled ground height is user supplied. No actor obstacles, events, jump/climb, or runtime overrides. Map header bounds are a display window, not a certified movement boundary.')

# Native PlayerControl checks an 8px look-ahead arc, not just the destination
# cell. For 16 headings these Q16 offsets use the pinned native sine table
# values at 0, 22.5, 45, 67.5, 90 degrees. Axes are +x east, +z south.
_SIN16=(0,25080,46341,60547,65536,60547,46341,25080,0,-25080,-46341,-60547,-65536,-60547,-46341,-25080)

def movement_probe(d,lookup,layer,xq,zq,ground,heading):
    """Static terrain-only heading review; no speed, actors, events or runtime overrides.

    Position and ground are Q16. Restrict to known display bounds; outside is
    unknown, not a proven wall. Each candidate needs all five native probes.
    """
    if type(heading) is not int or not 0<=heading<16:raise ValueError('Invalid heading')
    x0,z0,x1,z1=bounds(d)
    def probe(h):
        h%=16
        x=(xq+8*_SIN16[(h+4)%16])//Q
        z=(zq+8*_SIN16[h])//Q
        if not(x0<=x<x1 and z0<=z<z1 and 0<=x<2048 and 0<=z<2048):code=None
        else:
            idx=cell_index(d,layer,x,z)
            if idx is None:code=None
            else:
                _,b,s=d['cells'][idx]
                code=collision(b,height(tuple(d['shapes'][s]),x%16,z%16,lookup),ground)
        return dict(heading=h,pixel=[x,z],collisionCode=code,result=RESULTS[code])
    attempts=[]; selected=None
    for offset in (0,1,-1,2,-2,3,-3):
        h=(heading+offset)%16
        probes=[probe(h+delta) for delta in (0,1,-1,2,-2)]
        codes=[p['collisionCode'] for p in probes]
        status='blocked' if any(c not in (0,None) for c in codes) else 'unknown' if None in codes else 'clear'
        attempts.append(dict(heading=h,status=status,probes=probes))
        if status=='clear':
            if not any(a['status']=='unknown' for a in attempts[:-1]):selected=h
            break
    return dict(requestedHeading=heading,selectedHeading=selected,attempts=attempts,
                result='clear' if selected==heading else 'slide' if selected is not None else 'unknown' if any(a['status']=='unknown' for a in attempts) else 'blocked',
                assumption='Static 8px five-probe terrain review from pinned player_control.c; no actor collision, acceleration, runtime map changes, events, jumping or climbing. Not gameplay certification.')


def actor_contact_probe(player, actors, heading):
    """Screen a single native 4px contact probe using a supplied actor snapshot.

    Positions are signed Q16 triples in world x/y/z, radii are pixels. Actor
    list must describe active/script, collisionFlags and paused state; a
    pushable contact stays unresolved, since native push handling depends on
    further overlap, terrain, and sequential actor updates. No path simulation.
    """
    if type(heading) is not int or not 0 <= heading < 16:
        raise ValueError('Invalid heading')
    def validate(a):
        if (not isinstance(a['positionQ16'], (tuple,list)) or len(a['positionQ16'])!=3
            or any(type(v) is not int or not -(1<<31)<=v<(1<<31) for v in a['positionQ16'])
            or type(a['radius']) is not int or not 2<=a['radius']<=65535):
            raise ValueError('Invalid actor snapshot position or radius')
    validate(player)
    x,y,z=player['positionQ16']
    contact=(x+4*_SIN16[(heading+4)%16],y,z+4*_SIN16[heading])
    contacts=[];seen=set()
    for a in actors:
        slot=a['slot']
        if type(slot) is not int or not 0<=slot<64 or slot in seen:raise ValueError('Invalid or duplicate actor slot')
        seen.add(slot)
        if slot==player['slot'] or not a['active'] or not a['collisionFlags']&1:continue
        validate(a)
        # Native Field_CheckSpheresOverlap shifts the signed difference, not
        # each coordinate individually. Y participates; equality is not overlap.
        delta=[(v-w)>>16 for v,w in zip(a['positionQ16'],contact)]
        radius=player['radius']+a['radius']-4
        distance2=sum(v*v for v in delta)
        if distance2>=radius*radius:continue
        contacts.append(dict(slot=slot,deltaPixels=delta,distanceSquared=distance2,radiusSum=radius,
                             status='push-unresolved' if a['collisionFlags']&2 and not a['paused'] else 'solid-block'))
    status='blocked' if any(c['status']=='solid-block' for c in contacts) else 'unknown' if contacts else 'clear'
    return dict(result=status,heading=heading,contactQ16=contact,contacts=contacts,
                assumption='Single contact probe on a supplied actor snapshot. Not full native movement; pushable contacts, terrain, dynamic actors and later frames require runtime verification.')
