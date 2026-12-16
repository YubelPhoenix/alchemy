"""Compile an isolated travelling optical pulse from the installed Observatory beam.
Use Map Factory decoding and Statepack to prove cyclic transitions preserve cells.
"""
import argparse, hashlib, json
from pathlib import Path
from PIL import Image
from atmosphereforge import m, require
import statepack

REF='fab_observatory_desert_hall'

def author(out):
    s=m.Source.get(REF)
    require((s.W,s.H,s.offs)==(48,32,[(0,0),(48,0),(0,32)]),'unexpected hall layout')
    src=m.ROOT/m.MAPDIR/REF
    text=(src/'map.txt').read_text().splitlines(); rows=[r.split() for r in text[1:]]
    require(all(rows[2][x]=='0:ff:0' for x in range(96,112)),'animation donor occupied')
    mt=[tuple(t) for t in s.d['mt']]; start=1+max(v&1023 for r in mt for v in r)
    sheet=Image.open(src/'tiles_a.png').copy(); cache={}; next_tile=start
    base=[[s.cell(l,x,y) for y in range(s.H) for x in range(s.W)] for l in range(3)]
    powered=[r[:] for r in base]; highlights=[]; pixel_counts=[]
    for i,x in enumerate(range(23,39)):
        donor=tuple(s.d['cells'][128+96+i]); old=base[0][17*48+x]
        require(donor[1:]==old[1:]==(0,0) and donor[0]&0xf000==old[0]&0xf000,'beam collision mismatch')
        require(all(s.cell(l,x,17)[0]==0 for l in (1,2)),'beam occlusion')
        powered[0][17*48+x]=donor
        im=Image.new('P',(16,16)); im.putpalette(sheet.getpalette())
        for k,w in enumerate(mt[donor[0]&4095]):
            require(w>>12==6 and not w&0xc00,'beam tiles changed')
            n=w&1023; im.paste(sheet.crop((n%32*8,n//32*8,n%32*8+8,n//32*8+8)),(k%2*8,k//2*8))
        changed=0
        for y in (6,10):
            for xx in range(3,13):
                if im.getpixel((xx,y))==14: im.putpixel((xx,y),15); changed+=1
        require(changed>=12,'beam color provenance changed'); pixel_counts.append(changed)
        words=[]
        for k in range(4):
            xx,yy=k%2*8,k//2*8; tile=im.crop((xx,yy,xx+8,yy+8)); key=tile.tobytes()
            if key not in cache:
                # Preserve all existing tile bytes; use only otherwise unreferenced tail.
                orig=mt[donor[0]&4095][k]&1023
                oldtile=sheet.crop((orig%32*8,orig//32*8,orig%32*8+8,orig//32*8+8))
                if oldtile.tobytes()==key: cache[key]=orig
                else:
                    require(next_tile<512,'tile budget exceeded');cache[key]=next_tile;sheet.paste(tile,(next_tile%32*8,next_tile//32*8));next_tile+=1
            words.append(0x6000|cache[key])
        words=tuple(words)
        if words not in mt:mt.append(words)
        cell=((donor[0]&0xf000)|mt.index(words),*donor[1:]); highlights.append(cell); rows[2][96+i]=m.hexcell(cell)
    states=[powered]
    for i in list(range(15,-1,-1))+[15]:
        variant=[r[:] for r in powered];variant[0][17*48+23+i]=highlights[i];states.append(variant)
    spare,strips=statepack.pack(states,s.W,s.H)
    require(not statepack.verify(states,spare,strips,s.W,s.H),'statepack cyclic verification failed')
    require(all(a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000 for state in states for layer,orig in zip(state,powered) for a,b in zip(layer,orig)),'behavior change')
    out.mkdir(parents=True,exist_ok=False)
    (out/'map.txt').write_text(text[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (out/'metatiles.tsv').write_text(m.table_text((src/'metatiles.tsv').read_text().splitlines()[0],mt,True));sheet.save(out/'tiles_a.png')
    (out/'observatory_pulse.inc').write_text('/* Atmosphereforge machinery / Map Factory statepack: optical strip only. */\n#define OBS_PULSE_START 23\n#define OBS_PULSE_Z 17\n#define OBS_PULSE_COUNT 16\n#define OBS_PULSE_DONOR_X 96\n#define OBS_PULSE_NORMAL_ROW 1\n#define OBS_PULSE_LIT_ROW 2\n#define OBS_PULSE_SHIFT 4\n')
    receipt=dict(status='static_pass',map_row=s.row,new_tiles=next_tile-start,new_metatiles=len(mt)-len(s.d['mt']),states=len(states),changed_pixels_per_highlight=pixel_counts,behavior_invariant=True,source_hashes={n:hashlib.sha256((src/n).read_bytes()).hexdigest() for n in ('map.txt','metatiles.tsv','tiles_a.png')})
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt

def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);p.add_argument('--relay-cue',action='store_true');a=p.parse_args(argv);print(json.dumps((author_relay_cue if a.relay_cue else author)(a.out),indent=2));return 0


def author_relay_cue(out):
    s=m.Source.get(REF)
    require((s.W,s.H)==(48,32),'unexpected relay map')
    relay=[(x,z) for z in range(s.H) for x in range(s.W) if s.cell(0,x,z)[1]==54]
    require(relay==[(29,19)],f'relay trigger changed: {relay}')
    anchor=relay[0][0]-23
    require(0<=anchor<16,'relay is outside optical strip')
    for i in range(16):
        base=s.d['cells'][128+96+i]; lit=s.d['cells'][256+96+i]
        require(tuple(base[1:])==tuple(lit[1:])==(0,0),'pulse behavior changed')
        require(base[0]!=lit[0] and base[0]&0xf000==lit[0]&0xf000,'pulse donor changed')
        require(all(s.cell(l,23+i,17)[0]==0 for l in (1,2)),'pulse occlusion')
    out.mkdir(parents=True,exist_ok=False)
    (out/'observatory_relay_cue.inc').write_text('/* Atmosphereforge machinery: existing relay trigger 54 and powered strip. */\n#define OBS_RELAY_FOCUS_INDEX %d\n#define OBS_RELAY_STEP_FRAMES 3\n'%anchor)
    receipt=dict(status='static_pass',map_row=s.row,relay_cell=relay[0],focus_index=anchor,focus_cell=[23+anchor,17],step_frames=3,donors=16,assets_modified=False)
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt
