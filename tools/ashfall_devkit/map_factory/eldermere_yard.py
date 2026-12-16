"""Recreate the interrupted R480 local grain yard from the R479 source.
Native upper-art crate and sack donors, compact walkable threshing ground.
No palette expansion, world-map edit or quest flag changes.
"""
import argparse,json,random
from pathlib import Path
from PIL import Image,ImageDraw
import mapfab as m
import townforge,assetforge
P=Path('games/tbs/src/map/fab_eldermere')
SPEC=Path('docs/maritime-redevelopment/round218/eldermere-town.json')
PROPS={(30,14):(28,14),(31,14):(23,14)}
YARD={(x,15) for x in range(30,35)}|set(PROPS)
def author(out):
    out.mkdir(parents=True,exist_ok=True)
    s=m.Source.get('fab_eldermere');assert (s.W,s.H)==(42,34)
    plan=townforge.Plan(json.loads(SPEC.read_text()));plan.layout()
    assert all(y<plan.upper_y for x,y in YARD)
    donors=[]
    for (x,y),(sx,sy) in PROPS.items():
        prop=dict(source='fab_eldermere',origin=[sx,sy],w=1,h=1,cells=[[0,0]],overhead=[])
        review=assetforge.outdoor_review(prop)
        assert review['solid']==[(0,0)] or review['solid']==[[0,0]]
        assert review['art']==[(1,0,0)] or review['art']==[[1,0,0]]
        donors.append(dict(destination=[x,y],review=review))
    # Surrounding field ground and routes must remain connected.
    assert assetforge._connected({(x,y) for x in range(29,40) for y in range(7,17)}-set(PROPS))
    tables=m.Tables(s,existing=(s.d['mt'],s.d['shapes']))
    raw=(P/'map.txt').read_text().splitlines();rows=[r.split() for r in raw[1:]]
    sheet=Image.open(P/'tiles_b.png').copy();start=max(v&1023 for r in tables.mt for v in r)+1
    nt=start; rng=random.Random(480); seen={}; changed=[]
    for x,y in sorted(YARD):
        old=s.cell(0,x,y);assert old[1:]==(0,0) and s.cell(1,x,y)[0]==s.cell(2,x,y)[0]==1
        q=Image.new('P',(16,16),8); d=ImageDraw.Draw(q)
        for _ in range(28):
            px,py=rng.randrange(16),rng.randrange(16); d.point((px,py),fill=rng.choice([5,6,9,10]))
        for _ in range(4):
            px,py=rng.randrange(1,14),rng.randrange(1,15);d.line((px,py,px+1,py),fill=rng.choice([11,12,13]))
        words=[]
        for k in range(4):
            tx,ty=k%2*8,k//2*8;t=q.crop((tx,ty,tx+8,ty+8));key=t.tobytes()
            if key not in seen:
                assert 512<=nt<1024; idx=nt-512; box=(idx%32*8,idx//32*8,idx%32*8+8,idx//32*8+8)
                assert not any(sheet.crop(box).getdata());sheet.paste(t,box[:2]);seen[key]=nt;nt+=1
            words.append(0x1000|seen[key])
        words=tuple(words)
        if words not in tables.mt_index:tables.mt_index[words]=len(tables.mt);tables.mt.append(words)
        rows[y][x]=m.hexcell(((old[0]&0xf000)|tables.mt_index[words],255 if (x,y) in PROPS else 0,0))
        if (x,y) in PROPS:
            sx,sy=PROPS[x,y];ox,oy=s.offs[1];rows[y+oy][x+ox]=m.hexcell(s.cell(1,sx,sy))
        changed.append([x,y])
    grid=raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n'
    old_layers=m.parse_grid((P/'map.txt').read_text(),s.W,s.H);new_layers=m.parse_grid(grid,s.W,s.H)
    assert old_layers[2:]==new_layers[2:]
    assert sum(a!=b for a,b in zip(old_layers[0],new_layers[0]))==len(YARD)
    assert sum(a!=b for a,b in zip(old_layers[1],new_layers[1]))==len(PROPS)
    (out/'map.txt').write_text(grid);(out/'metatiles.tsv').write_text(m.table_text((P/'metatiles.tsv').read_text().splitlines()[0],tables.mt,True));sheet.save(out/'tiles_b.png')
    receipt=dict(changed=changed,solid=[list(p) for p in PROPS],donors=donors,new_tiles=nt-start,metatiles=len(tables.mt),palette_rows_added=0,region='local-only',townforge_upper_y=plan.upper_y)
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);author(p.parse_args().out)
