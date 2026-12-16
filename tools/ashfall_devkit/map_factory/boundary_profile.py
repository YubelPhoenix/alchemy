"""Read-only exact native frame review for Map Factory's layered_boundary op."""
import hashlib,json
import mapfab as mf
import assetforge as af


def review(profile):
    mf.need(isinstance(profile,dict) and set(profile)=={'source','rect','north','south','repeat'},'boundary profile: malformed contract')
    r=profile['rect']; rep=profile['repeat']; n,s=profile['north'],profile['south']
    mf.need(isinstance(r,list) and len(r)==4 and all(type(v) is int for v in r) and
            type(n) is int and type(s) is int and n>0 and s>0 and
            isinstance(rep,list) and len(rep)==2 and all(type(v) is int for v in rep), 'boundary profile: invalid dimensions')
    x,y,w,h=r; ix,iy=rep; src=mf.Source.get(profile['source'])
    mf.need(0<=x and 0<=y and x+w<=src.W and y+h<=src.H and w>=3 and n<=iy<h-s and 0<ix<w-1,
            'boundary profile: invalid source frame/repeat')
    # Fingerprint only the eight actual strips, not the unrelated interior.
    rects=[[x,y,1,n],[x+ix,y,1,n],[x+w-1,y,1,n],
           [x,y+iy,1,1],[x+w-1,y+iy,1,1],
           [x,y+h-s,1,s],[x+ix,y+h-s,1,s],[x+w-1,y+h-s,1,s]]
    digests=[]
    for X,Y,W,H in rects:
        for yy in range(Y,Y+H):
            for xx in range(X,X+W):
                c=src.cell(0,xx,yy)
                mf.need(c[1]==mf.MB_WALL and tuple(src.d['shapes'][c[2]])==(0,0,0,0), 'boundary profile: source cell is not a flat solid wall')
                mf.need(any(not src.transparent(li,src.cell(li,xx,yy)[0]&4095) for li in (1,2)), 'boundary profile: missing layered wall artwork')
                for li in range(3):
                    c=src.cell(li,xx,yy)
                    if li: mf.need(c[1]==0 and tuple(src.d['shapes'][c[2]])==(0,0,0,0), 'boundary profile: unsafe upper metadata')
                    for word in src.d['mt'][c[0]&4095]:
                        a=src.d['header'][7+li]*512+(word&1023)
                        mf.need(1<=a//512<=min(3,len(src.d['art'])), 'boundary profile: unresolved tile data')
                        if any(mf.viewer.tile_pixels(src.d['art'],a,word)):
                            mf.need(word>>12<14, 'boundary profile: unresolved palette')
        d=af.donor_review(dict(source=profile['source'],origin=[X,Y],w=W,h=H,cells=[],overhead=[]))
        digests.append(d['sha256'])
    digest=hashlib.sha256(json.dumps([profile,digests],sort_keys=True).encode()).hexdigest()
    return dict(sha256=digest,north=n,south=s,strips=rects,strip_sha256=digests,
                note='Exact authored frame donor; joins and runtime priority require visual/native review.')
