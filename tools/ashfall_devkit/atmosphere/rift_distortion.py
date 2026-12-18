"""Nexus-local texture refraction: source-bound pixel displacement, native state strips.
Never writes shared Umbral art, collision, shape, palette, or actor resources.
"""
import argparse, copy, hashlib, json, math
from pathlib import Path
from PIL import Image, ImageChops
from atmosphereforge import m, require
import statepack

REF='fab_rift_nexus'
X,Z,W,H=19,33,2,4
PHASES=8
DONOR_X,DONOR_Z=80,104

def author(out):
    s=m.Source.get(REF); src=m.ROOT/m.MAPDIR/REF; d=copy.deepcopy(s.d)
    require(s.row==251 and (s.W,s.H,s.offs)==(40,42,[(0,0),(40,0),(0,42)]),'unexpected Nexus map')
    require(s.labels[1:]==['Tileset_PaletteUmbralCross','Tileset_UmbralCrossCompositeA','Tileset_UmbralCrossCompositeB','Tileset_UmbralCrossCompositeC','Tileset_UmbralCrossCompositeD'],'source art changed')
    require(not d['issues'] and not d['animationInventory']['destinationTiles'],'unexpected map dependencies')
    base=[[tuple(s.cell(l,x,y)) for y in range(s.H) for x in range(s.W)] for l in range(3)]
    mt=d['mt']; oldmt=len(mt); start=1+max(v&1023 for r in mt for v in r); next_tile=start
    sheet=Image.open(m.ROOT/m.MAPDIR/'map_191/tiles_a.png').copy(); cache={}; states=[]; metrics=[]
    p=m.project(); before,missing=p.render(s.row); require(not missing,'unresolved render')
    for phase in range(PHASES):
        st=[r[:] for r in base]
        for z in range(Z,Z+H):
            for x in range(X,X+W):
                c=base[0][z*s.W+x]; require(c[1:]==(0,0) and all(s.cell(l,x,z)==(0,0,0) for l in (1,2)),'not flat unobscured floor')
                words=[]
                for k,v in enumerate(mt[c[0]&4095]):
                    bank=v>>12; require(bank in (7,8) and (v&1023)<512,'not expected convergence material')
                    pix=m.viewer.tile_pixels(s.d['art'],512+(v&1023),v); require(all(pix),'transparent receiver')
                    # A moving, low-amplitude wave through the textures; clamp to the
                    # tile's own palette and source pixels. The outer patch fades to zero.
                    gx=x*16+(k%2)*8; gz=z*16+(k//2)*8
                    vals=[]
                    for i in range(64):
                        u,j=i%8,i//8; px=gx+u; pz=gz+j
                        edge=min(1,(px-X*16)/6,((X+W)*16-1-px)/6,(pz-Z*16)/8,((Z+H)*16-1-pz)/8)
                        shift=round(2*edge*math.sin(2*math.pi*(phase/PHASES-(pz-Z*16)/48)))
                        # mirrored sampling at 8px material boundaries, preserving all opacity.
                        q=u+shift; q=-q if q<0 else 14-q if q>7 else q
                        vals.append(pix[j*8+q])
                    key=tuple(vals)
                    if key==tuple(pix): words.append(v); continue
                    if key not in cache:
                        require(next_tile<512,'local tile capacity exhausted')
                        cache[key]=next_tile; tile=Image.new('P',(8,8));tile.putdata(vals);sheet.paste(tile,(next_tile%32*8,next_tile//32*8));next_tile+=1
                    words.append((bank<<12)|cache[key])
                if words not in mt:mt.append(words)
                st[0][z*s.W+x]=((c[0]&0xf000)|mt.index(words),*c[1:])
        states.append(st)
    d['art'][0]=(sheet.width,list(sheet.getdata()))
    lines=(src/'map.txt').read_text().splitlines(); rows=[r.split() for r in lines[1:]]
    require(lines[0]=='grid:128x128\tat:0,0\tfill:0:0:0','unknown map fill policy')
    while len(rows)<DONOR_Z+H: rows.append([])
    for row in rows[DONOR_Z:DONOR_Z+H]: row.extend(['0:0:0']*(DONOR_X+PHASES*W-len(row)))
    # Full rectangles: any phase can follow any other phase, even after menu or lag.
    for phase,st in enumerate(states):
        spare={}; strips=[]
        for j in range(H):
            dx=DONOR_X+phase*W;dy=DONOR_Z+j
            for i in range(W):
                require(rows[dy][dx+i] in ('0:0:0','0:ff:0'),'donor occupied')
                cell=st[0][(Z+j)*s.W+X+i];rows[dy][dx+i]=m.hexcell(cell);spare[dx+i,dy]=cell
            strips.append((dx,dy,W,X,Z+j))
        for prev in [base,*states]: require(not statepack.verify([prev,st],spare,[strips],s.W,s.H),'phase replay mismatch')
        require(all(a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000 for la,lb in zip(base,st) for a,b in zip(la,lb)),'metadata changed')
        preview=copy.deepcopy(d)
        for j in range(H):
            for i in range(W):preview['cells'][(Z+j)*128+X+i]=st[0][(Z+j)*s.W+X+i]
        im,missing,_=p.render_detailed(s.row,scene_data=preview); require(not missing,'phase unresolved')
        diff=ImageChops.difference(before.convert('RGB'),im.convert('RGB')); bbox=diff.getbbox(); require(bbox and bbox[0]>=X*16 and bbox[1]>=Z*16 and bbox[2]<=(X+W)*16 and bbox[3]<=(Z+H)*16,'distortion mask leaked')
        metrics.append(dict(phase=phase,pixels=sum(v!=(0,0,0) for v in diff.crop(bbox).getdata()),bbox=bbox))
        out.mkdir(parents=True,exist_ok=True);im.crop((240,464,400,640)).resize((320,352),Image.Resampling.NEAREST).save(out/f'phase-{phase}.png')
    off,missing,_=p.render_detailed(s.row,scene_data=d); require(not missing and off.tobytes()==before.tobytes(),'base art changed')
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (out/'metatiles.tsv').write_text(m.table_text((src/'metatiles.tsv').read_text().splitlines()[0],mt,True));sheet.save(out/'tiles_a.png')
    (out/'rift_refraction.inc').write_text(f'''/* Atmosphereforge: Nexus-local state strips. */
static s32 sNexusRefractionTick;
static void UmbralRift_UpdateRefraction(void) {{
  s32 phase, j;
  if (!UMBRAL_SCENE_IS(UmbralNexus) || !gFieldWork ||
      gFieldWork->busy || !gFieldWork->transitionActive ||
      gFieldWork->mode!=ACTOR_SYSTEM_MAP || gLagFramesShown>1 ||
      gFieldWork->messageWindow || gFieldWork->encounter ||
      gFieldWork->pauseMenu || gFieldWork->fieldMenu || gFieldWork->psynergyActing) return;
  if ((sNexusRefractionTick++ & 15)!=0) return;
  phase=((sNexusRefractionTick-1)>>4)&7;
  for (j=0;j<{H};j++)
    MapGrid_CopyCells({DONOR_X}+phase*{W},{DONOR_Z}+j,{W},1,{X},{Z}+j);
}}
''')
    receipt=dict(map=s.row,source=s.labels,rect=[X,Z,W,H],phases=metrics,new_tiles=next_tile-start,new_metatiles=len(mt)-oldmt,metadata_invariant=True,base_exact=True,all_phase_pairs_verified=True,shared_art_unchanged=True,source_hashes={n:hashlib.sha256((src/n).read_bytes()).hexdigest() for n in ('map.txt','metatiles.tsv')})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt

def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args(argv);print(json.dumps(author(a.out),indent=2));return 0
