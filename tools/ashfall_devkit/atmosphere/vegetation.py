"""Map-local wind-driven vegetation: preserve tree trunk, metadata, palette and other art."""
import argparse, copy, hashlib, json
from pathlib import Path
from PIL import Image, ImageChops
from atmosphereforge import m, require
import statepack

REF='fab_caer_vareth'
X,Z,W,H=3,3,3,3
DX,DZ=80,108


def bend(pixels, amount):
    require(len(pixels)==48*48 and amount in range(-2,3),'invalid crown')
    out=[]
    for y in range(48):
        shift=round(amount*(47-y)/47)
        for x in range(48):
            sx=x-shift
            out.append(pixels[y*48+sx] if 0<=sx<48 else 0)
    return out


def author(out):
    s=m.Source.get(REF); src=m.ROOT/m.MAPDIR/REF; d=copy.deepcopy(s.d)
    require(s.row==280 and (s.W,s.H,s.offs)==(52,38,[(0,0),(52,0),(0,38)]),'unexpected scene layout')
    require(not d['issues'] and d['header'][7:10]==[0,2,2] and not d['packingPatch'],'source dependencies')
    require(d['dependencies'][str(src/'tiles_b.png').replace(str(m.ROOT)+'/', '')]==[280],'shared tiles')
    base=[[tuple(s.cell(l,x,y)) for y in range(s.H) for x in range(s.W)] for l in range(3)]
    require([[base[2][z*s.W+x][0]&4095 for x in range(X,X+W)] for z in range(Z,Z+H)]==[[1,46,1],[49,61,275],[57,66,276]],'tree art changed')
    require(base[2][6*s.W+4][0]&4095==274,'trunk changed')
    mt=d['mt']; oldmt=len(mt); used={cb*512+(w&1023) for cb in set(d['header'][7:10]) for r in mt for w in r}
    used.update(d['animationInventory']['sourceTiles']);used.update(d['animationInventory']['destinationTiles'])
    available=iter(i for i in range(1024,1536) if i not in used);cache={}; crown=[0]*(48*48)
    for j in range(H):
        for i in range(W):
            c=base[2][(Z+j)*s.W+X+i]
            for k,v in enumerate(mt[c[0]&4095]):
                addr=1024+(v&1023); pix=m.viewer.tile_pixels(s.d['art'],addr,v)
                require(not any(pix) or v>>12==4,'unexpected crown palette')
                require(addr not in d['animationInventory']['destinationTiles'],'animated source')
                for yy in range(8):
                    off=(j*16+k//2*8+yy)*48+i*16+k%2*8;crown[off:off+8]=pix[yy*8:yy*8+8]
    require(all(not crown[y*48+x] for y in range(48) for x in (0,1,46,47)),'insufficient edge clearance')
    states=[]; metrics=[];p=m.project();before,miss=p.render(s.row);require(not miss,'unresolved base')
    for amount in range(-2,3):
        bent=bend(crown,amount);require(sum(bool(x) for x in bent)==sum(bool(x) for x in crown),'clipped crown')
        st=[r[:] for r in base]
        for j in range(H):
            for i in range(W):
                c=base[2][(Z+j)*s.W+X+i];words=mt[c[0]&4095][:]
                for k,v in enumerate(words):
                    ox=i*16+k%2*8;oy=j*16+k//2*8
                    vals=tuple(bent[(oy+y)*48+ox+x] for y in range(8) for x in range(8));orig=tuple(crown[(oy+y)*48+ox+x] for y in range(8) for x in range(8))
                    if vals==orig:continue
                    if vals not in cache:
                        addr=next(available,None);require(addr is not None,'tile capacity exhausted');cache[vals]=addr
                        block,t=divmod(addr,512);width,data=d['art'][block-1];sx=t%(width//8)*8;sy=t//(width//8)*8
                        for yy in range(8):data[(sy+yy)*width+sx:(sy+yy)*width+sx+8]=vals[yy*8:yy*8+8]
                    words[k]=0x4000|(cache[vals]-1024)
                if words not in mt:mt.append(words)
                st[2][(Z+j)*s.W+X+i]=((c[0]&0xf000)|mt.index(words),*c[1:])
        states.append(st)
    lines=(src/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
    require(lines[0]=='grid:128x128\tat:0,0\tfill:0:0:0','unknown grid')
    width=len(rows[0]);require(DX+5*W<=width,'donor row overflow')
    while len(rows)<DZ+H:rows.append(['0:0:0']*width)
    out.mkdir(parents=True,exist_ok=False)
    for phase,st in enumerate(states):
        spare={};strips=[];preview=copy.deepcopy(d)
        for j in range(H):
            sx=DX+phase*W;sy=DZ+j
            for i in range(W):
                require(rows[sy][sx+i]=='0:0:0','occupied donor')
                cell=st[2][(Z+j)*s.W+X+i];rows[sy][sx+i]=m.hexcell(cell);spare[sx+i,sy]=cell;preview['cells'][(Z+j+s.H)*128+X+i]=cell
            strips.append((sx,sy,W,X,Z+j+s.H))
        for prev in states:require(not statepack.verify([prev,st],spare,[strips],s.W,s.H),'phase replay mismatch')
        require(all(a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000 for la,lb in zip(base,st) for a,b in zip(la,lb)),'metadata altered')
        im,miss,_=p.render_detailed(s.row,scene_data=preview);require(not miss,'unresolved state')
        diff=ImageChops.difference(before.convert('RGB'),im.convert('RGB'));bb=diff.getbbox();require((phase==2 and bb is None) or (phase!=2 and bb and bb[0]>=X*16 and bb[1]>=Z*16 and bb[2]<=(X+W)*16 and bb[3]<=(Z+H)*16),'unexpected visible mask')
        metrics.append(dict(phase=phase,amount=phase-2,pixels=sum(v!=(0,0,0) for v in diff.crop(bb).getdata()) if bb else 0,bbox=bb));im.crop((32,32,112,112)).resize((320,320),Image.Resampling.NEAREST).save(out/f'phase-{phase}.png')
    off,miss,_=p.render_detailed(s.row,scene_data=d);require(not miss and off.tobytes()==before.tobytes(),'base art changed')
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n');(out/'metatiles.tsv').write_text(m.table_text((src/'metatiles.tsv').read_text().splitlines()[0],mt,True))
    sheet=Image.open(src/'tiles_b.png').copy();sheet.putdata(d['art'][1][1]);sheet.save(out/'tiles_b.png')
    (out/'caer_vareth_vegetation.inc').write_text('''/* Atmosphereforge: wind-driven tree crown, fixed trunk and collision. */
static s32 sCaerVegetationPhase;
static void Northroad_UpdateCaerVegetation(s32 wind) {
    s32 phase;
    phase=wind < -28672 ? 0 : wind < -8192 ? 1 : wind <=8192 ? 2 : wind <=28672 ? 3 : 4;
    if (phase==sCaerVegetationPhase) return;
    MapGrid_CopyCells(80+phase*3,108,3,3,3,41);
    sCaerVegetationPhase=phase;
}
''')
    receipt=dict(map=s.row,source='northwest tree crown',phases=metrics,new_tiles=len(cache),new_metatiles=len(mt)-oldmt,metadata_invariant=True,base_exact=True,all_phase_pairs_verified=True,palette_unchanged=True,source_hashes={n:hashlib.sha256((src/n).read_bytes()).hexdigest() for n in ('map.txt','metatiles.tsv','tiles_b.png')})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt


def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);a=p.parse_args(argv);print(json.dumps(author(a.out),indent=2));return 0
