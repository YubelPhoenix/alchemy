"""Source-bound heat refraction on the existing Observatory summit parallax vista.
Uses native Map Factory project decoding rather than Source (which intentionally
rejects non-unit parallax). Only local backdrop metatile donors and unused art.
"""
import argparse,copy,hashlib,json,math
from pathlib import Path
from PIL import Image,ImageChops
from atmosphereforge import m,require
import statepack

ROW=256
REF='fab_observatory_desert_summit'
W,H=32,24
Z=27
BAND_H=2
PHASES=4
DONOR=100

def author(out):
 p=m.project();d0=p.load(ROW);d=copy.deepcopy(d0);src=m.ROOT/m.MAPDIR/REF
 require(p.rows[ROW][0]=='Field_FabObservatoryDesertSummit' and d['header']==[0,0,64,48,2,2,3,1,1,1,0,0],'unexpected summit map')
 require(d['layers']==[[0,0,16,16,0,0,255,255],[64,0,16,16,0,0,255,255],[0,48,12,12,0,0,255,255]],'existing parallax changed')
 require(not d['issues'] and not d['animationInventory']['destinationTiles'],'unexpected map dependencies')
 base=[[tuple(d['cells'][(oy+y)*128+ox+x]) for y in range(H) for x in range(W)] for ox,oy in ((0,0),(32,0),(0,24))]
 mt=d['mt'];oldmt=len(mt);start=1+max(v&1023 for r in mt for v in r);next_tile=start
 require(start==780,'original art capacity changed')
 # A source-index image of only the selected distant mountain band; sample across
 # tile seams instead of mirroring individual tiles. Both rows use bank 4.
 pixels=Image.new('P',(W*16,BAND_H*16));
 for j in range(BAND_H):
  for x in range(W):
   c=base[2][(Z-24+j)*W+x];require(c[1:]==(0,0),'unexpected backdrop metadata')
   for k,v in enumerate(mt[c[0]&4095]):
    require(v>>12==4,'different source palette in band')
    px=m.viewer.tile_pixels(d0['art'],512+(v&1023),v);require(all(px),'transparent background')
    t=Image.new('P',(8,8));t.putdata(px);pixels.paste(t,(16*x+k%2*8,16*j+k//2*8))
 cache={};states=[];metrics=[];before,missing=p.render(ROW,selected=2);require(not missing,'unresolved vista')
 # Three distinct moving distortions plus original. Endpoints fade to zero;
 # amplitude at most two pixels; same bank across each row and no wrap seam.
 for phase in range(PHASES):
  st=[r[:] for r in base];warp=Image.new('P',pixels.size)
  for y in range(pixels.height):
   edge=min(1,y/5,(pixels.height-1-y)/5)
   offset=0 if phase==0 else round(2*edge*math.sin(2*math.pi*((phase-1)/3-y/24)))
   for x in range(pixels.width):warp.putpixel((x,y),pixels.getpixel((max(0,min(pixels.width-1,x+offset)),y)))
  for j in range(BAND_H):
   for x in range(W):
    c=base[2][(Z-24+j)*W+x];words=[]
    for k,v in enumerate(mt[c[0]&4095]):
     xx=16*x+k%2*8;yy=16*j+k//2*8;vals=tuple(warp.crop((xx,yy,xx+8,yy+8)).getdata());orig=tuple(pixels.crop((xx,yy,xx+8,yy+8)).getdata())
     if vals==orig:words.append(v);continue
     if vals not in cache:
      require(next_tile<1024,'native summit tile capacity exhausted');cache[vals]=next_tile
      block,t=divmod(512+next_tile,512);width,data=d['art'][block-1];sx=t%(width//8)*8;sy=t//(width//8)*8
      for y in range(8):data[(sy+y)*width+sx:(sy+y)*width+sx+8]=vals[y*8:y*8+8]
      next_tile+=1
     words.append(0x4000|cache[vals])
    if words not in mt:mt.append(words)
    st[2][(Z-24+j)*W+x]=((c[0]&0xf000)|mt.index(words),*c[1:])
  states.append(st)
  metrics.append(sum(a!=b for a,b in zip(pixels.getdata(),warp.getdata())))
 require(states[0]==base and all(metrics[i]>0 for i in range(1,PHASES)),'phase generation failed')
 spare={};strips=[];lines=(src/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
 require(lines[0]=='grid:128x128\tat:0,0\tfill:0:ff:0','unknown map fill')
 while len(rows)<DONOR+PHASES*BAND_H:rows.append([])
 for phase,st in enumerate(states):
  ss=[]
  for j in range(BAND_H):
   dy=DONOR+phase*BAND_H+j;rows[dy].extend(['0:ff:0']*(W-len(rows[dy])))
   for x in range(W):
    require(rows[dy][x]=='0:ff:0','donor occupied');v=st[2][(Z-24+j)*W+x];rows[dy][x]=m.hexcell(v);spare[x,dy]=v
   ss.append((0,dy,W,0,Z+j))
  strips.append(ss)
 for phase,st in enumerate(states):
  for prev in states:require(not statepack.verify([prev,st],spare,[strips[phase]],W,H),'statepack replay mismatch')
  require(all(a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000 for la,lb in zip(base,st) for a,b in zip(la,lb)),'metadata altered')
  preview=copy.deepcopy(d)
  for j in range(BAND_H):
   for x in range(W):preview['cells'][(Z+j)*128+x]=st[2][(Z-24+j)*W+x]
  im,missing,_=p.render_detailed(ROW,selected=2,scene_data=preview);require(not missing,'unresolved phase')
  diff=ImageChops.difference(before.convert('RGB'),im.convert('RGB'));bb=diff.getbbox();require((phase==0 and bb is None) or (phase>0 and bb and bb[1]>=16*(Z-24) and bb[3]<=16*(Z-24+BAND_H)),'effect outside band')
  out.mkdir(parents=True,exist_ok=True);im.save(out/f'phase-{phase}.png')
 for li in (0,1):
  a,ma=p.render(ROW,selected=li);b,mb,_=p.render_detailed(ROW,selected=li,scene_data=d);require(not ma and not mb and a.tobytes()==b.tobytes(),'foreground artwork changed')
 (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
 (out/'metatiles.tsv').write_text(m.table_text((src/'metatiles.tsv').read_text().splitlines()[0],mt,True))
 for i,(_,data) in enumerate(d['art']):
  if data==d0['art'][i][1]:continue
  name=f'tiles_{"abc"[i]}.png';sheet=Image.open(src/name).copy();sheet.putdata(data);sheet.save(out/name)
 (out/'observatory_heat.inc').write_text('''/* Atmosphereforge: isolated summit BG1 backdrop, existing 12/16 parallax. */
static s32 sObservatoryHeatPhase;
static s32 sObservatoryHeatCue;
/* Eventforge owns this scope only during the existing summit record. */
static void Observatory_SetHeatCue(s32 enabled) {
  if (gSaveBlock.sceneId!=(s32)&SceneId_ObservatorySummit) return;
  sObservatoryHeatCue=enabled;
  if (enabled && sObservatoryHeatPhase!=0) {
    MapGrid_CopyCells(0,100,32,2,0,27);
    sObservatoryHeatPhase=0;
  }
}
static void Observatory_UpdateHeat(void) {
  s32 phase;
  if (gSaveBlock.sceneId!=(s32)&SceneId_ObservatorySummit || !gFieldWork ||
      sObservatoryHeatCue || gFieldWork->busy || !gFieldWork->transitionActive ||
      gFieldWork->mode!=ACTOR_SYSTEM_MAP || gLagFramesShown>1 ||
      gFieldWork->messageWindow || gFieldWork->encounter ||
      gFieldWork->pauseMenu || gFieldWork->fieldMenu || gFieldWork->psynergyActing) return;
  /* The authored background uses the saved active-field clock, not frameCount.
   * No night shimmer, no change to palette, actor or DMA ownership. */
  phase=AshfallClock_Darkness(gSaveBlock.ashfallDayClock)>=4 ? 0 :
      (AshfallClock_Phase(gSaveBlock.ashfallDayClock)>>4)&3;
  if (phase==sObservatoryHeatPhase) return;
  MapGrid_CopyCells(0,100+phase*2,32,2,0,27);
  sObservatoryHeatPhase=phase;
}
''')
 receipt=dict(map_row=ROW,existing_parallax=[12,12],band=[0,Z,W,BAND_H],new_tiles=next_tile-start,new_metatiles=len(mt)-oldmt,phase_pixel_counts=metrics,metadata_invariant=True,foreground_exact=True,all_phase_pairs_verified=True,source_hashes={n:hashlib.sha256((src/n).read_bytes()).hexdigest() for n in ('map.s','map.txt','metatiles.tsv','tiles_b.png')})
 (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt

def main(argv):
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args(argv);print(json.dumps(author(a.out),indent=2));return 0
