"""Compile map-local roadside shrub contact states; no shared graphics or collision edits."""
import argparse,copy,hashlib,json
from pathlib import Path
from PIL import Image,ImageChops
from atmosphereforge import m,require
import statepack

REF='fab_caer_vareth'
SHRUBS=((17,18),(31,32))
W,H=3,2
DX,DZ=80,112

def bend(pixels,amount):
    require(len(pixels)==48*32 and amount in range(-2,3),'invalid shrub bend')
    result=[]
    for y in range(32):
        row=pixels[y*48:(y+1)*48];occupied=[x for x,v in enumerate(row) if v]
        require(not occupied or occupied[-1]<32,'shrub pixels outside reviewed depth region')
        shift=round(amount*(31-y)/31)
        if occupied:shift=max(-occupied[0],min(31-occupied[-1],shift))
        result.extend(row[x-shift] if 0<=x-shift<32 else 0 for x in range(48))
    return result

def author(out):
    s=m.Source.get(REF); src=m.ROOT/m.MAPDIR/REF; d=copy.deepcopy(s.d)
    require(s.row==280 and (s.W,s.H,s.offs)==(52,38,[(0,0),(52,0),(0,38)]),'unexpected scene layout')
    require(not d['issues'] and d['header'][7:10]==[0,2,2] and not d['packingPatch'],'source dependencies')
    require(d['dependencies'][str(src/'tiles_b.png').replace(str(m.ROOT)+'/', '')]==[280],'shared tiles')
    base=[[tuple(s.cell(l,x,y)) for y in range(s.H) for x in range(s.W)] for l in range(3)]
    def patch(x,z):return [base[2][(z+j)*s.W+x+i] for j in range(H) for i in range(W)]
    original=patch(*SHRUBS[0]);require(original==patch(*SHRUBS[1]),'nonidentical shrubs')
    require([c[0]&4095 for c in original]==[0,46,1,49,61,1],'source shrub changed')
    require(all(base[0][(z+1)*s.W+x+i][1:]==(0,0) for x,z in SHRUBS for i in range(W)),'roadside crossing no longer passable')
    mt=d['mt'];oldmt=len(mt);used={cb*512+(w&1023) for cb in set(d['header'][7:10]) for r in mt for w in r}
    used.update(d['animationInventory']['sourceTiles']);used.update(d['animationInventory']['destinationTiles'])
    available=iter(i for i in range(1024,1536) if i not in used);cache={};pixels=[0]*(48*32)
    for i,c in enumerate(original):
        for k,v in enumerate(mt[c[0]&4095]):
            addr=1024+(v&1023);pix=m.viewer.tile_pixels(s.d['art'],addr,v)
            require(not any(pix) or v>>12==4,'unexpected shrub palette')
            require(addr not in d['animationInventory']['destinationTiles'],'animated source')
            for yy in range(8):
                off=(i//W*16+k//2*8+yy)*48+i%W*16+k%2*8;pixels[off:off+8]=pix[yy*8:yy*8+8]
    require(all(not pixels[y*48+x] for y in range(32) for x in (0,1,46,47)),'insufficient edge clearance')
    lines=(src/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
    require(lines[0]=='grid:128x128\tat:0,0\tfill:0:0:0','unknown grid')
    width=len(rows[0]);require(DX+5*W<=width,'donor row overflow')
    while len(rows)<DZ+H:rows.append(['0:0:0']*width)
    out.mkdir(parents=True,exist_ok=False)
    p=m.project();before,miss=p.render(s.row);require(not miss,'unresolved base')
    metrics=[];states=[];donors={}
    for phase in range(5):
        shifted=bend(pixels,phase-2);require(sum(map(bool,shifted))==sum(map(bool,pixels)),'clipped shrub')
        require(all(not shifted[y*48+x] for y in range(32) for x in range(32,48)),'escaped shrub depth region')
        st=[r[:] for r in base];cells=[]
        for i,c in enumerate(original):
            words=mt[c[0]&4095][:]
            for k,v in enumerate(words):
                ox=i%W*16+k%2*8;oy=i//W*16+k//2*8
                vals=tuple(shifted[(oy+y)*48+ox+x] for y in range(8) for x in range(8));orig=tuple(pixels[(oy+y)*48+ox+x] for y in range(8) for x in range(8))
                if vals==orig:continue
                if vals not in cache:
                    addr=next(available,None);require(addr is not None,'tile capacity exhausted');cache[vals]=addr
                    block,t=divmod(addr,512);w,data=d['art'][block-1];sx=t%(w//8)*8;sy=t//(w//8)*8
                    for yy in range(8):data[(sy+yy)*w+sx:(sy+yy)*w+sx+8]=vals[yy*8:yy*8+8]
                words[k]=0x4000|(cache[vals]-1024)
            if words not in mt:mt.append(words)
            cell=((c[0]&0xf000)|mt.index(words),*c[1:]);cells.append(cell)
            sx=DX+phase*W+i%W;sy=DZ+i//W
            require(rows[sy][sx]=='0:0:0','occupied donor');rows[sy][sx]=m.hexcell(cell);donors[sx,sy]=cell
            for x,z in SHRUBS:st[2][(z+i//W)*s.W+x+i%W]=cell
        states.append(st)
        preview=copy.deepcopy(d)
        for x,z in SHRUBS:
            for i,cell in enumerate(cells):preview['cells'][(z+s.H+i//W)*128+x+i%W]=cell
        im,miss,_=p.render_detailed(s.row,scene_data=preview);require(not miss,'unresolved state')
        diff=ImageChops.difference(before.convert('RGB'),im.convert('RGB'));bb=diff.getbbox()
        require((phase==2)==(bb is None),'unexpected neutral or empty state')
        changed=[(x,y) for y in range(im.height) for x in range(im.width) if diff.getpixel((x,y))!=(0,0,0)]
        require(all(any(a*16<=x<(a+W)*16 and b*16<=y<(b+H)*16 for a,b in SHRUBS) for x,y in changed),'unexpected visible mask')
        metrics.append(dict(phase=phase,pixels=len(changed),bbox=bb));im.crop((17*16,18*16,20*16,20*16)).resize((192,128),Image.Resampling.NEAREST).save(out/f'phase-{phase}.png')
        require(all(a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000 for la,lb in zip(base,st) for a,b in zip(la,lb)),'metadata altered')
    for phase,st in enumerate(states):
        strips=[(DX+phase*W,DZ+j,W,x,z+s.H+j) for x,z in SHRUBS for j in range(H)]
        for prev in states:require(not statepack.verify([prev,st],donors,[strips],s.W,s.H),'phase replay mismatch')
    off,miss,_=p.render_detailed(s.row,scene_data=d);require(not miss and off.tobytes()==before.tobytes(),'base art changed')
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n');(out/'metatiles.tsv').write_text(m.table_text((src/'metatiles.tsv').read_text().splitlines()[0],mt,True))
    sheet=Image.open(src/'tiles_b.png').copy();sheet.putdata(d['art'][1][1]);sheet.save(out/'tiles_b.png')
    (out/'caer_vareth_reactive_vegetation.inc').write_text('''/* Atmosphereforge: two roadside shrubs; local art, no collision changes. */
static unsigned char sCaerShrubPhase[2];
static void Northroad_ResetCaerShrubs(void) {
    sCaerShrubPhase[0]=sCaerShrubPhase[1]=2;
}
static void Northroad_UpdateCaerShrubs(void) {
    static const s16 coords[2][2]={{17,18},{31,32}};
    struct Actor *leader=Actor_GetById(ACTOR_PARTY_LEADER);
    s32 i;
    if (!leader || leader->paused) return;
    for (i=0;i<2;i++) {
        s32 x=coords[i][0],z=coords[i][1];
        s32 dx=leader->x.part.pixel-(x*16+24),dz=leader->z.part.pixel-(z*16+28);
        s32 target=2,phase=sCaerShrubPhase[i];
        if (dx>=-22 && dx<=22 && dz>=-8 && dz<=12) {
            if (leader->velocityX>0) target=3;
            else if (leader->velocityX<0) target=0;
        }
        if (phase==target) continue;
        phase+=phase<target?1:-1;
        MapGrid_CopyCells(80+phase*3,112,3,2,x,z+38);
        sCaerShrubPhase[i]=phase;
    }
}
''')
    receipt=dict(map=s.row,shrubs=SHRUBS,phases=metrics,new_tiles=len(cache),new_metatiles=len(mt)-oldmt,metadata_invariant=True,base_exact=True,all_phase_pairs_verified=True,palette_unchanged=True,source_hashes={n:hashlib.sha256((src/n).read_bytes()).hexdigest() for n in ('map.txt','metatiles.tsv','tiles_b.png')})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt

def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);a=p.parse_args(argv);print(json.dumps(author(a.out),indent=2));return 0
