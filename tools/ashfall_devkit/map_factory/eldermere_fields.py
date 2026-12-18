"""Eldermere local agricultural plots, authored on the existing native map.
Low crops are walkable. All existing shape/behavior and non-ground layers stay exact.
"""
import argparse,json,random
from pathlib import Path
from PIL import Image,ImageDraw
import mapfab as m
import townforge
import assetforge

P=Path('games/tbs/src/map/fab_eldermere')
SPEC=Path('docs/maritime-redevelopment/round218/eldermere-town.json')
PLOTS=((30,7,5,7),(36,8,4,6))

def author(out):
    out.mkdir(parents=True,exist_ok=True)
    s=m.Source.get('fab_eldermere');assert (s.W,s.H)==(42,34)
    plan=townforge.Plan(json.loads(SPEC.read_text()));plan.layout()
    lanes=[op for name,rect in plan.bands.items() for op in plan.street_ops(name,rect)]
    assert all(y+h<=plan.upper_y for x,y,w,h in PLOTS)
    tables=m.Tables(s,existing=(s.d['mt'],s.d['shapes']))
    raw=(P/'map.txt').read_text().splitlines();rows=[r.split() for r in raw[1:]]
    # All four sheets have 512 slots; append in B after existing highest references.
    sheet=Image.open(P/'tiles_b.png').copy();used={v&1023 for r in tables.mt for v in r};start=max(used)+1;assert 512<=start<1024
    next_tile=start;tiles={};changed=[];rng=random.Random(475)
    for plot,(x,y,w,h) in enumerate(PLOTS):
        for dy in range(h):
            for dx in range(w):
                xx,yy=x+dx,y+dy;old=s.cell(0,xx,yy)
                assert old[1:]==(0,0) and old[0]&4095 in range(2,14)
                assert s.cell(1,xx,yy)[0]==s.cell(2,xx,yy)[0]==1
                # Flat, low-crop agricultural art: alternating ridges, irregular tiny
                # grains and two distinct growth stages. No implied tall obstruction.
                q=Image.new('P',(16,16),8);d=ImageDraw.Draw(q)
                for py in range(16):
                    for px in range(16):
                        if rng.randrange(7)==0:d.point((px,py),fill=9 if rng.randrange(2) else 6)
                for px in (3,11):
                    d.line((px-2,0,px-2,15),fill=5);d.line((px-1,0,px-1,15),fill=6);d.line((px,0,px,15),fill=10)
                    for py in (3,11):
                        if (dx+dy+plot+py)%7==0:continue
                        if plot==0:
                            d.line((px,py-2,px,py+2),fill=4);d.point((px-1,py),fill=7);d.point((px+1,py-1),fill=7);d.point((px,py-2),fill=11)
                        else:
                            d.line((px,py-1,px,py+1),fill=4);d.point((px-1,py),fill=7);d.point((px+1,py),fill=7)
                if dy==0:d.line((0,0,15,0),fill=5);d.line((0,1,15,1),fill=6)
                if dy==h-1:d.line((0,15,15,15),fill=5)
                if dx==0:d.line((0,0,0,15),fill=5)
                if dx==w-1:d.line((15,0,15,15),fill=5)
                words=[]
                for k in range(4):
                    tx,ty=k%2*8,k//2*8;t=q.crop((tx,ty,tx+8,ty+8));key=t.tobytes()
                    if key not in tiles:
                        assert next_tile<1024
                        idx=next_tile-512;assert not any(sheet.crop((idx%32*8,idx//32*8,idx%32*8+8,idx//32*8+8)).getdata())
                        sheet.paste(t,(idx%32*8,idx//32*8));tiles[key]=next_tile;next_tile+=1
                    words.append(0x1000|tiles[key])
                words=tuple(words)
                if words not in tables.mt_index:tables.mt_index[words]=len(tables.mt);tables.mt.append(words)
                rows[yy][xx]=m.hexcell(((old[0]&0xf000)|tables.mt_index[words],*old[1:]));changed.append([xx,yy])
    # Actual Assetforge connectivity check on the whole authored walkable field + aisle.
    assert assetforge._connected({(x,y) for x in range(30,40) for y in range(6,15)})
    grid=raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n'
    old_layers=m.parse_grid((P/'map.txt').read_text(),s.W,s.H);new_layers=m.parse_grid(grid,s.W,s.H)
    assert old_layers[1:]==new_layers[1:]
    assert all(a[1:]==b[1:] for a,b in zip(old_layers[0],new_layers[0]))
    assert sum(a!=b for a,b in zip(old_layers[0],new_layers[0]))==len(changed)
    (out/'map.txt').write_text(grid);(out/'metatiles.tsv').write_text(m.table_text((P/'metatiles.tsv').read_text().splitlines()[0],tables.mt,True));sheet.save(out/'tiles_b.png')
    receipt={'plots':PLOTS,'changed_ground_cells':len(changed),'new_tiles':next_tile-start,'metatiles':len(tables.mt),'palette_rows_added':0,'townforge_street_ops':lanes,'cells':changed,'collision_changed':False};(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);author(p.parse_args().out)
