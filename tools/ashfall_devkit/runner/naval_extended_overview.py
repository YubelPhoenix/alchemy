#!/usr/bin/env python3
"""Prepare/restore matched diagnostic terrain and native R-overview picture.
A default collision-derived chart, NOT a navigation authorization.
"""
import argparse, hashlib, json
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from naval_extended_world import ROOT, TABLE, EXTENT, block_id, build
PICTURE=Path('games/tbs/src/graphics/world_map/picture.png')
HEADER=Path('games/tbs/include/ashfall_extended_world.h')
LEFT,TOP,WIDTH,HEIGHT=18,2,216,136
COLORS=[(0,0,0),(24,34,48),(42,66,79),(37,78,112),(44,96,132),(80,132,147),(93,151,91),(63,112,76),(152,147,98),(153,161,167),(200,210,210),(104,113,102),(59,68,76),(236,226,194),(102,116,124),(184,193,201)]
def digest(b):return hashlib.sha256(b).hexdigest()
def transform(x,z):
    return LEFT+min(WIDTH-1,max(0,int(x)*WIDTH//EXTENT)),TOP+min(HEIGHT-1,max(0,int(z)*HEIGHT//EXTENT))
def extended_raster(t):
    tiles=np.asarray(t.tiles,dtype=np.uint8);meta=np.asarray(t.metatiles,dtype=np.int32);planes=[]
    for layer in (0,1):
        lookup=tiles[meta+layer*256].reshape(-1,2,2,4,4).transpose(0,1,3,2,4).reshape(-1,8,8)
        plane=np.empty((3072,3072),dtype=np.uint8)
        for z in range(24):
            for x in range(24):
                row,col=divmod(block_id(x,z,layer),32)
                ids=np.array([[int(v,16)&0xffff for v in r[col*16:col*16+16]] for r in t.blocks[row*16:row*16+16]])
                plane[z*128:(z+1)*128,x*128:(x+1)*128]=lookup[ids].transpose(0,2,1,3).reshape(128,128)
        planes.append(plane)
    return np.where(planes[1],planes[1],np.where(planes[0],planes[0],7))
def chart(t,report,cells):
    data=extended_raster(t)
    confirmed=np.repeat(np.repeat(cells,8,axis=0),8,axis=1)
    old=np.zeros(data.shape,bool);old[:2048,:2048]=True
    crop=np.zeros_like(old);crop[:1024,1024:2048]=True
    authored=np.zeros_like(old)
    for x,z,l,_,new in report['edits']:
        if l==0 and new:authored[z//4:z//4+8,x//4:x//4+8]=True
    out=np.full(data.shape,12,np.uint8);water=np.isin(data,[1,2,3,4]);land=~water
    out[water&(confirmed|crop)]=3;out[(data==4)&(confirmed|crop)]=4
    out[old&land&~crop]=11;visible=(crop|authored)&land
    out[visible]=6;out[visible&(data==6)]=5;out[visible&(data==9)]=7
    out[visible&np.isin(data,[10,11,12])]=8;out[visible&np.isin(data,[13,14,15])]=9
    # Majority coverage over exact inverse transform bins, no geographic crop.
    xs=(np.arange(WIDTH+1)*3072+WIDTH-1)//WIDTH;zs=(np.arange(HEIGHT+1)*3072+HEIGHT-1)//HEIGHT;scores=[]
    for k in range(len(COLORS)):
        counts=np.pad((out==k).astype(np.int32),((1,0),(1,0))).cumsum(0,dtype=np.int32).cumsum(1,dtype=np.int32)
        v=counts[zs[:,None],xs];scores.append(v[1:,1:]-v[1:,:-1]-v[:-1,1:]+v[:-1,:-1])
    reduced=np.argmax(scores,axis=0).astype(np.uint8)
    im=Image.new('P',(240,160),1);im.putpalette([v for rgb in COLORS for v in (c&248 for c in rgb)]+[0]*(224*3-len(COLORS)*3))
    d=ImageDraw.Draw(im);d.rectangle((LEFT-1,TOP-1,LEFT+WIDTH,TOP+HEIGHT),outline=14)
    im.paste(Image.fromarray(reduced,'P'),(LEFT,TOP));d=ImageDraw.Draw(im);font=ImageFont.load_default()
    d.text((5,141),'TEST MAP',font=font,fill=13);d.rectangle((72,144,79,151),fill=12,outline=14)
    d.text((84,141),'UNVERIFIED / NO TRAVEL',font=font,fill=15)
    return im,reduced
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument('--apply',action='store_true');g.add_argument('--restore',action='store_true');p.add_argument('--shoreline',action='store_true',help='apply collision-preserving native coastal water transition pass');a=p.parse_args()
    files={'blocks':ROOT/TABLE,'picture':ROOT/PICTURE};meta=a.out/'overview.json'
    if a.restore:
        r=json.loads(meta.read_text());original={k:(a.out/(k+'.original')).read_bytes() for k in files}
        for k,f in files.items():
            assert digest(original[k])==r['files'][k]['original_sha256'],k
            assert digest(f.read_bytes())==r['files'][k]['candidate_sha256'],k
        for k,f in files.items():f.write_bytes(original[k])
        return
    a.out.mkdir(parents=True,exist_ok=False);text=(ROOT/HEADER).read_text()
    for k,v in [('LEFT',LEFT),('TOP',TOP),('WIDTH',WIDTH),('HEIGHT',HEIGHT)]:assert f'#define ASHFALL_OVERVIEW_{k} {v}\n' in text,k
    t,b,c,r,cells=build()
    if a.shoreline:
        from naval_shoreline import retile, payload
        from naval_terrain import Terrain
        r['shoreline']=retile(t,Terrain(),r,cells)
        c=payload(t.blocks);r['candidate_sha256']=digest(c)
    from naval_gaia_boundary import require_interior_placement
    require_interior_placement(t,r)
    im,reduced=chart(t,r,cells);buf=BytesIO();im.save(buf,format='PNG');pic=buf.getvalue();fixtures=[]
    for region in r['regions']:
        x,z=region['walking_fixture'];sx,sy=transform(x,z);color=int(reduced[sy-TOP,sx-LEFT]);assert color in (6,7,8,9),(region,color)
        fixtures.append(dict(name=region['name'],world=[x,z],screen=[sx,sy],palette_index=color))
    old={k:f.read_bytes() for k,f in files.items()};assert old['blocks']==b
    new={'blocks':c,'picture':pic};r['overview']={'inset':[LEFT,TOP,WIDTH,HEIGHT],'fixtures':fixtures,'warning':'Default collision-derived chart. Grey = unverified space; subdued land outside old picture; no new travel or encounters approved.'}
    r['files']={k:{'original_sha256':digest(old[k]),'candidate_sha256':digest(new[k])} for k in files};meta.write_text(json.dumps(r,indent=2)+'\n');im.save(a.out/'overview-art.png')
    for k,f in files.items():(a.out/(k+'.original')).write_bytes(old[k])
    for k,f in files.items():f.write_bytes(new[k])
    print(json.dumps({'overview':r['overview'],'files':r['files']},indent=2))
if __name__=='__main__':main()
