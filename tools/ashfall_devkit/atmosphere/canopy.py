"""Caer Vareth canopy shade: map-local source grass, native donor strips.
Uses existing RGB555 grass ramp, no palette ownership or shared sprite edits.
"""
import argparse, copy, hashlib, json
from pathlib import Path
from PIL import Image, ImageChops
from atmosphereforge import m, require
import statepack

REF='fab_caer_vareth'
X,Z,W,H=3,5,3,3
DX,DZ=80,100


def shade(x,z,phase):
    # Source tree trunk at (72,96); broad dappled shadow beneath its crown.
    q=((x-72)/23)**2+((z-98)/17)**2
    if q>=1 or phase==0: return 0
    # Ordered edge dither, not a time-varying strobe.
    threshold=((0,2),(3,1))[z%2][x%2]/4
    strength=(1-q)*phase
    return min(2, int(strength+1-threshold)) if strength>threshold else 0


def author(out):
    s=m.Source.get(REF); src=m.ROOT/m.MAPDIR/REF; d=copy.deepcopy(s.d)
    require(s.row==280 and (s.W,s.H,s.offs)==(52,38,[(0,0),(52,0),(0,38)]),'unexpected capital map')
    require(not d['issues'] and d['header'][7:10]==[0,2,2] and not d['packingPatch'],'unresolved/changed layout')
    require([s.cell(2,x,6)[0]&4095 for x in range(3,6)]==[1,274,1],'tree source changed')
    base=[[tuple(s.cell(l,x,y)) for y in range(s.H) for x in range(s.W)] for l in range(3)]
    mt=d['mt']; oldmt=len(mt); used={cb*512+(w&1023) for cb in set(d['header'][7:10]) for r in mt for w in r}
    used.update(d['animationInventory']['destinationTiles']); used.update(d['animationInventory']['sourceTiles'])
    available=iter(i for i in range(512,1024) if i not in used); cache={}; states=[]; p=m.project(); before,missing=p.render(s.row);require(not missing,'base unresolved')
    for phase in range(3):
        st=[r[:] for r in base]
        for z in range(Z,Z+H):
            for x in range(X,X+W):
                c=base[0][z*s.W+x]; require(c[0]&4095 in (79,141),'not source grass')
                words=list(mt[c[0]&4095]); new=words[:]
                for k,v in enumerate(words):
                    require(v>>12==0,'grass palette changed')
                    a=v&1023; pix=m.viewer.tile_pixels(s.d['art'],a,v);require(set(pix)<={12,13,14},'grass ramp changed')
                    gx=x*16+k%2*8; gz=z*16+k//2*8
                    vals=tuple(max(10,b-shade(gx+i%8,gz+i//8,phase)) for i,b in enumerate(pix))
                    if vals==tuple(pix):continue
                    if vals not in cache:
                        addr=next(available,None); require(addr is not None,'tile capacity exhausted');cache[vals]=addr
                        block,t=divmod(addr,512);width,data=d['art'][block-1];sx=t%(width//8)*8;sy=t//(width//8)*8
                        for yy in range(8):data[(sy+yy)*width+sx:(sy+yy)*width+sx+8]=vals[yy*8:yy*8+8]
                    new[k]=cache[vals]
                if new not in mt:mt.append(new)
                st[0][z*s.W+x]=((c[0]&0xf000)|mt.index(new),*c[1:])
        states.append(st)
    lines=(src/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
    require(lines[0]=='grid:128x128\tat:0,0\tfill:0:0:0','unknown map fill policy')
    while len(rows)<DZ+H:rows.append([])
    # Rectangular packed map source. Extend every row to the original width.
    width=len(rows[0]);require(DX+3*W<=width,'donor exceeds packed row')
    for row in rows:row.extend(['0:0:0']*(width-len(row)))
    out.mkdir(parents=True,exist_ok=False); metrics=[]
    for phase,st in enumerate(states):
        spare={}; strips=[]
        for j in range(H):
            sx=DX+phase*W;sy=DZ+j
            for i in range(W):
                require(rows[sy][sx+i]=='0:0:0','donor occupied')
                cell=st[0][(Z+j)*s.W+X+i];rows[sy][sx+i]=m.hexcell(cell);spare[sx+i,sy]=cell
            strips.append((sx,sy,W,X,Z+j))
        for prev in states:require(not statepack.verify([prev,st],spare,[strips],s.W,s.H),'phase replay mismatch')
        require(all(a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000 for la,lb in zip(base,st) for a,b in zip(la,lb)),'metadata altered')
        preview=copy.deepcopy(d)
        for j in range(H):
            for i in range(W):preview['cells'][(Z+j)*128+X+i]=st[0][(Z+j)*s.W+X+i]
        im,miss,_=p.render_detailed(s.row,scene_data=preview);require(not miss,'phase unresolved')
        diff=ImageChops.difference(before.convert('RGB'),im.convert('RGB'));bb=diff.getbbox();require((phase==0 and bb is None) or (phase>0 and bb and bb[0]>=X*16 and bb[1]>=Z*16 and bb[2]<=(X+W)*16 and bb[3]<=(Z+H)*16),'shade leaked')
        metrics.append(dict(phase=phase,pixels=sum(v!=(0,0,0) for v in diff.crop(bb).getdata()) if bb else 0,bbox=bb)); im.crop((16,40,128,144)).resize((336,312),Image.Resampling.NEAREST).save(out/f'phase-{phase}.png')
    off,miss,_=p.render_detailed(s.row,scene_data=d);require(not miss and off.tobytes()==before.tobytes(),'base art changed')
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (out/'metatiles.tsv').write_text(m.table_text((src/'metatiles.tsv').read_text().splitlines()[0],mt,True))
    for i,(_,data) in enumerate(d['art']):
        if data==s.d['art'][i][1]:continue
        name=f'tiles_{"abc"[i]}.png';sheet=Image.open(src/name).copy();sheet.putdata(data);sheet.save(out/name)
    (out/'caer_vareth_canopy.inc').write_text(f'''/* Atmosphereforge canopy: local daylight shade under existing tree. */
static s32 sCaerCanopyPhase;
static void Northroad_UpdateCaerCanopy(void) {{
    s32 phase;
    if (!NORTHROAD_SCENE_IS(NorthroadCaerVareth) || !gFieldWork ||
        gFieldWork->busy || !gFieldWork->transitionActive ||
        gFieldWork->mode!=ACTOR_SYSTEM_MAP || gLagFramesShown>1 ||
        gFieldWork->messageWindow || gFieldWork->encounter ||
        gFieldWork->pauseMenu || gFieldWork->fieldMenu || gFieldWork->psynergyActing) return;
    phase=AshfallClock_Darkness(gSaveBlock.ashfallDayClock);
    phase=phase<2 ? 2 : phase<4 ? 1 : 0;
    if (phase==sCaerCanopyPhase) return;
    MapGrid_CopyCells({DX}+phase*{W},{DZ},{W},{H},{X},{Z});
    sCaerCanopyPhase=phase;
}}
''')
    receipt=dict(map=s.row,source='existing northwest tree',rect=[X,Z,W,H],phases=metrics,new_tiles=len(cache),new_metatiles=len(mt)-oldmt,metadata_invariant=True,base_exact=True,all_phase_pairs_verified=True,palette_unchanged=True,source_hashes={n:hashlib.sha256((src/n).read_bytes()).hexdigest() for n in ('map.txt','metatiles.tsv','tiles_a.png','palette.png')})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt


def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);a=p.parse_args(argv);print(json.dumps(author(a.out),indent=2));return 0
