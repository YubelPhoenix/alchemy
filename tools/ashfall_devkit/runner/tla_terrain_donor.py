#!/usr/bin/env python3
"""Reversible, collision-identical TLA temperate ground donor prototype.
Run only on matched expanded terrain/chart. No palette writes, no original metatile
replacement, no donor region/flags/scene IDs. Not a complete terrain importer.
"""
import argparse, hashlib, json
from io import BytesIO
from pathlib import Path
import numpy as np
from PIL import Image
from naval_extended_world import ROOT, TABLE, ExtendedTerrain, address, payload
from naval_extended_overview import extended_raster
from tla_geography_audit import tla_decode

ART=Path('games/tbs/src/graphics/world_map')
META=Path('games/tbs/src/map/default/metatiles.tsv')
COLL=Path('games/tbs/src/map/default/collision.txt')
ANIM=Path('games/tbs/src/map/default/tileset_anims.tsv')
DONOR=Path('games/tla/src/graphics/world_map')
DONOR_META=(947,1680,2375,3608)
BASE_META=0x1b

def digest(b):return hashlib.sha256(b).hexdigest()
def tiled(a):return a.reshape(8,8,16,8).transpose(0,2,1,3).reshape(-1,8,8)
def untiled(a):return a.reshape(8,16,8,8).transpose(0,2,1,3).reshape(64,128)
def palette(p):return np.array(Image.open(p).getpalette(),dtype=np.int32).reshape(-1,3)//8

def animation_slots(path):
    v=[int(x,0) for l in path.read_text().splitlines()[1:] for x in l.split()];i=0;slots=set()
    while i<len(v):
        s=v[i];i+=1
        if s==0xffff:return slots
        if s>>8 in (0xfd,0xfe):continue
        n,d,_=v[i:i+3];i+=3
        assert 0<=d<512 and 0<n<=512-d,(s,n,d)
        slots.update(range(d,d+n))
        if s<512:slots.update(range(s,s+n))
    raise ValueError('missing animation terminator')

def palette_mapping(src,dst):
    # Keep index zero transparent; map opaque colors in 5-bit GBA RGB space.
    dist=((src[:,None]-dst[None,1:224])**2).sum(2)
    mapping=dist.argmin(1)+1;mapping[0]=0
    return mapping,dist

def donor_plan(t,root=ROOT):
    _,_,_,meta,shapes=tla_decode(root)
    referenced={k for row in t.metatiles for k in row}
    animated=animation_slots(root/ANIM)
    # Include source/destination animations in both layers; snow replacement IDs
    # 10-12 and 26-28 and zero remain reserved, even though no allocation uses them.
    free=sorted(set(range(1,256))-referenced-{k%256 for k in animated}-{10,11,12,26,27,28})
    source_ids=sorted({int(k) for i in DONOR_META for k in meta[i]})
    assert len(source_ids)<=len(free),(source_ids,free)
    assert np.all(shapes[0,source_ids]==7),'not a pure grass donor'
    assert all(np.all(np.array(t.tiles[k])==7) for k in t.metatiles[BASE_META])
    # 0x02010000..0x02018000 before actor sprite slots; do not extend into them.
    assert (len(t.metatiles)+len(DONOR_META))*4<=0x8000
    src=palette(root/DONOR/'palette_a.png');dst=palette(root/ART/'palette_a.png')
    for i in (1,2):assert np.array_equal(src,palette(root/DONOR/f'tiles_a{i}.png'))
    for i in ('a','b'):assert np.array_equal(dst,palette(root/ART/f'tiles_{i}.png'))
    mapping,dist=palette_mapping(src,dst)
    donor=np.concatenate([tiled(np.array(Image.open(root/DONOR/f'tiles_a{i}.png'))) for i in (1,2)])
    result=[]
    for i,slot in zip(source_ids,free):
        a=donor[i];assert a.min()>0
        b=mapping[a].astype('uint8');err=((src[a]-dst[b])**2).sum(2)
        assert b.min()>0 and b.max()<224 and err.max()<=16,(i,err.max())
        result.append(dict(source=i,slot=slot,source_indices=sorted(map(int,np.unique(a))),max_rgb5_squared_error=int(err.max()),pixels=b.tolist()))
    return result,{i:len(t.metatiles)+j for j,i in enumerate(DONOR_META)},meta,free

def prepare(out,overview,root=ROOT):
    t=ExtendedTerrain(root,block_rows=656);r=json.loads(overview.read_text());assert digest((root/TABLE).read_bytes())==r['files']['blocks']['candidate_sha256']
    before=extended_raster(t); slots,ids,meta,free=donor_plan(t,root);alloc={x['source']:x['slot'] for x in slots}
    files={'blocks':TABLE,'meta':META,'collision':COLL,'tiles_a':ART/'tiles_a.png','tiles_b':ART/'tiles_b.png'}
    originals={k:(root/p).read_bytes() for k,p in files.items()};new={}
    # Preserve the palette and all 246 referenced tile patterns, including the upper bank.
    for k in ('tiles_a','tiles_b'):
        image=Image.open(BytesIO(originals[k]));tiles=tiled(np.array(image)).copy();old=tiles.copy();offset=0 if k=='tiles_a' else 128
        changed=[]
        for s in slots:
            j=s['slot']-offset
            if 0<=j<128:tiles[j]=np.array(s['pixels'],dtype=np.uint8);changed.append(j)
        assert all(np.array_equal(tiles[i],old[i]) for i in range(128) if i not in changed)
        image.putdata(untiled(tiles).ravel());buf=BytesIO();image.save(buf,format='PNG');new[k]=buf.getvalue()
    meta_text=originals['meta'].decode();assert meta_text.endswith('\n')
    for i in DONOR_META:
        row=tuple(alloc[int(k)] for k in meta[i]);t.metatiles.append(row);meta_text+='\t'.join(hex(k) for k in row)+'\n'
    new['meta']=meta_text.encode();lines=originals['collision'].decode().splitlines();row_indices=[i for i,l in enumerate(lines) if l.strip()];data=[lines[i].split() for i in row_indices];assert len(data)==128 and all(len(l)==16 for l in data)
    for s in slots:
        tile=s['slot'];t.tiles[tile]=tuple((7,7,7,7) for _ in range(4))
        for k in range(4):data[(tile//16)*4+k][tile%16]='7777'
    # Retain exact formatting of original untouched lines; only replace selected rows.
    for s in slots:
        for k in range(4):
            i=s['slot']//16*4+k;lines[row_indices[i]]=' '.join(data[i])
    new['collision']=('\n'.join(lines)+'\n').encode()
    # Reparse serialized table, not just the in-memory expected collision masks.
    parsed=[l.split() for l in new['collision'].decode().splitlines() if l.strip()]
    reparsed=[tuple(tuple(int(v,16) for v in parsed[y+i][x]) for i in range(4)) for y in range(0,len(parsed),4) for x in range(16)]
    assert reparsed==t.tiles
    edits=[];fixtures=[];authored={(x,z) for x,z,l,_,n in r['edits'] if l==0 and n==BASE_META}
    for reg in r['regions']:
        x,z=reg['walking_fixture'];cx=x//32*32;cz=z//32*32
        # Place art only on authored grass inside a compact patch visible from the test start.
        for zz in range(cz-160,cz+192,32):
            for xx in range(cx-160,cx+192,32):
                if (xx,zz) not in authored or xx<8192 or t.cell(xx,zz,0)!=BASE_META or t.cell(xx,zz,1)!=0xc80:continue
                if (xx//32+2*zz//32)%3==0:continue
                donor_id=DONOR_META[(xx//32+zz//32)%len(DONOR_META)];new_id=ids[donor_id];row,col=address(xx,zz,0);t.blocks[row][col]=format(new_id,'x');edits.append([xx,zz,BASE_META,new_id])
        local=[e for e in edits if abs(e[0]-cx)<=160 and abs(e[1]-cz)<=160];assert local
        start=min(local,key=lambda e:(abs(e[0]+16-x)+abs(e[1]+16-z),e[0],e[1]));fixtures.append(dict(name=reg['name'],world=[start[0]+16,start[1]+16],cells=len(local),rect=[cx-192,cz-192,cx+224,cz+224]))
    new['blocks']=payload(t.blocks);after=extended_raster(t);assert np.array_equal(before,after),'collision changed'
    out.mkdir(parents=True,exist_ok=False)
    for k,p in files.items():
        (out/(k+'.original')).write_bytes(originals[k]);(out/(k+'.candidate')).write_bytes(new[k])
    report=dict(files={k:{'path':str(p),'original_sha256':digest(originals[k]),'candidate_sha256':digest(new[k])} for k,p in files.items()},slots=slots,available_slots=free,metatiles=ids,edits=edits,fixtures=fixtures,collision_samples=int(before.size),changed_collision_samples=0,warning='Diagnostic art-only patch. Original metatile rows/palette/land/collision unchanged; full donor coastline, forest, mountains and region art remain outstanding.')
    (out/'donor.json').write_text(json.dumps(report,indent=2)+'\n');return report

def change(out,restore=False,root=ROOT):
    r=json.loads((out/'donor.json').read_text());a,b=('candidate','original') if restore else ('original','candidate')
    for k,f in r['files'].items():
        assert digest((root/f['path']).read_bytes())==f[a+'_sha256'],k
        assert digest((out/(k+'.'+b)).read_bytes())==f[b+'_sha256'],k
    for k,f in r['files'].items():(root/f['path']).write_bytes((out/(k+'.'+b)).read_bytes())

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);p.add_argument('--overview',type=Path);p.add_argument('--restore',action='store_true');p.add_argument('--apply',action='store_true');a=p.parse_args()
    if a.restore:change(a.out,True);return
    r=prepare(a.out,a.overview)
    if a.apply:change(a.out)
    print(json.dumps({k:v for k,v in r.items() if k not in ('slots','edits')},indent=2))
if __name__=='__main__':main()
