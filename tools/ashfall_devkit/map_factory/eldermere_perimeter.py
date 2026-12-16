"""Map-local Eldermere boundary art; existing collision and all routes retained.
Native Vale-area fence art (map_093), adapted to existing full local palette.
Use Map Factory's source/tables and Assetforge exact donor review, without
regenerating the previously authored town or changing the world geography.
"""
import argparse,json
from pathlib import Path
from PIL import Image
import mapfab as m
import assetforge as af
import townforge
P=Path('games/tbs/src/map/fab_eldermere')
SPEC=Path('docs/maritime-redevelopment/round218/eldermere-town.json')

def author(out):
    out.mkdir(parents=True,exist_ok=True)
    s=m.Source.get('fab_eldermere'); donor=m.Source.get('map_093'); w,h=s.W,s.H
    assert (w,h)==(42,34)
    plan=townforge.Plan(json.loads(SPEC.read_text()));plan.layout()
    specs={'nw':(1,22),'rail':(2,22),'west':(1,24)}
    reviews={k:af.donor_review(dict(source='map_093',origin=list(xy),w=1,h=1,cells=[[0,0]],overhead=[])) for k,xy in specs.items()}
    assert all(v['blocked']==[(0,0)] and (1,0,0) in v['art'] for v in reviews.values())
    # Render only the fence's actual transparent upper-art pixels, not donor grass or unrelated props.
    def pixels(src,li,cell):
        pic=Image.new('RGBA',(16,16))
        for k,word in enumerate(src.d['mt'][cell[0]&4095]):
            addr=src.d['header'][7+li]*512+(word&1023)
            vals=m.viewer.tile_pixels(src.d['art'],addr,word)
            tile=Image.new('RGBA',(8,8));tile.putdata([(*src.d['palette'][(word>>12)*16+p],255 if p else 0) for p in vals]);pic.paste(tile,((k%2)*8,(k//2)*8))
        return pic
    art={k:pixels(donor,1,donor.cell(1,*xy)) for k,xy in specs.items()}
    art['ne']=art['nw'].transpose(Image.Transpose.FLIP_LEFT_RIGHT);art['east']=art['west'].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    banks=[s.d['palette'][16*r:16*(r+1)] for r in range(14)]
    tables=m.Tables(s,existing=(s.d['mt'],s.d['shapes']))
    sheet=Image.open(P/'tiles_b.png').copy(); nt=max(v&1023 for r in tables.mt for v in r)+1
    start=nt; known={}; max_error=0; raw=(P/'map.txt').read_text().splitlines();rows=[r.split() for r in raw[1:]]
    def store(pic):
        nonlocal nt,max_error
        words=[]
        for k in range(4):
            tx,ty=k%2*8,k//2*8; vals=list(pic.crop((tx,ty,tx+8,ty+8)).getdata()); colors=set(p[:3] for p in vals if p[3])
            if not colors:words.append(0);continue
            def err(a,b):return sum((a[i]-b[i])**2 for i in range(3))
            def mapping(r):return {c:min(range(1,16),key=lambda j:err(c,banks[r][j])) for c in colors}
            choices=[mapping(r) for r in range(14)]
            r=min(range(14),key=lambda r:sum(err(p[:3],banks[r][choices[r][p[:3]]]) for p in vals if p[3]))
            mp=choices[r];max_error=max(max_error,max(err(c,banks[r][j]) for c,j in mp.items()))
            q=bytes(mp[p[:3]] if p[3] else 0 for p in vals)
            if q not in known:
                assert 512<=nt<1024; idx=nt-512; box=(idx%32*8,idx//32*8,idx%32*8+8,idx//32*8+8)
                assert not any(sheet.crop(box).getdata()); tile=Image.new('P',(8,8));tile.putdata(q);sheet.paste(tile,box[:2]);known[q]=nt;nt+=1
            words.append(r<<12|known[q])
        key=tuple(words)
        if key not in tables.mt_index:tables.mt_index[key]=len(tables.mt);tables.mt.append(key)
        return tables.mt_index[key]
    targets={(x,0):'nw' if x==0 else 'ne' if x==w-1 else 'rail' for x in range(w)}
    targets.update({(x,y):kind for x,kind in [(0,'west'),(w-1,'east')] for y in range(1,32)})
    changes=[]
    for (x,y),kind in sorted(targets.items()):
        assert s.cell(0,x,y)[1]==255
        # Put the fence behind existing tree artwork; where both upper layers are occupied,
        # composite it into the existing ground, preserving the original upper art exactly.
        li=next((l for l in (1,2) if s.transparent(l,s.cell(l,x,y)[0]&4095)),0)
        old=s.cell(li,x,y);pic=art[kind]
        if li==0:pic=Image.alpha_composite(pixels(s,0,old),pic)
        else:assert old[1:]==(0,0)
        idx=store(pic);ox,oy=s.offs[li]
        rows[y+oy][x+ox]=m.hexcell(((old[0]&0xf000)|idx,old[1],old[2]));changes.append([x,y,li,kind])
    grid=raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n'
    old_layers=m.parse_grid((P/'map.txt').read_text(),w,h);new_layers=m.parse_grid(grid,w,h)
    assert all(a[1:]==b[1:] for l,k in zip(old_layers,new_layers) for a,b in zip(l,k))
    assert sum(a!=b for l,k in zip(old_layers,new_layers) for a,b in zip(l,k))==len(targets)
    assert all(s.cell(0,x,y)[1]==255 for x in range(w) for y in (0,32,33))
    (out/'map.txt').write_text(grid);(out/'metatiles.tsv').write_text(m.table_text((P/'metatiles.tsv').read_text().splitlines()[0],tables.mt,True));sheet.save(out/'tiles_b.png')
    receipt=dict(donor=reviews,changes=changes,collision_changes=0,tiles_added=nt-start,palette_rows_added=0,max_squared_rgb_error=max_error,existing_public_exit='not installed; west boundary remains closed until coordinated',townforge_upper_y=plan.upper_y)
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print({k:v for k,v in receipt.items() if k not in ('donor','changes')});print('cells',len(changes))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);author(p.parse_args().out)
